"""Maillage des scènes en blocs pour le moteur 3D du site, au format binaire « NVX1 ».

Ce que fait ce module, une fois pour toutes (le navigateur n'a plus qu'à dérouler les faces) :
- faces visibles seulement (une face collée à un bloc plein est retirée) ;
- ombre de contact aux coins (« occlusion ambiante » à la manière du jeu) ;
- ombre portée du soleil, cuite par lancer de rayons dans la grille ;
- lumière des blocs qui brillent (élio, torches, lave), cuite aux coins ;
- ordre d'apparition de chaque bloc (pour l'animation « l'île se construit »).

Format NVX1 (petit-boutiste) :
  en-tête 32 octets : "NVX1", version u8, nb matières u8, réserve u16, nb faces u32,
                      boîte englobante en 1/16 de bloc (min x,y,z, max x,y,z : int16 × 6), soleil (int8 × 3), réserve u8
  matières : 12 octets chacune : couleur rvb, couleur 2 rvb, motif, drapeaux, bruit, 3 octets libres
  faces : 20 octets chacune : x, y, z (int16, 1/16 de bloc), du, dv (u8), direction (u8), matière (u8),
          occlusion des 4 coins (2 bits chacun), soleil des 4 coins (2 bits chacun), ordre (u8),
          matière de la lumière reçue (u8), lumière des 4 coins (4 bits chacun, u16), 4 octets libres
"""
import gzip, math, struct
import blocs as B

# Directions : origine, axe U, axe V (U × V = normale)
DIRS = ["+x", "-x", "+y", "-y", "+z", "-z"]
NORMALES = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
AXES_U = [(0, 0, -1), (0, 0, 1), (1, 0, 0), (1, 0, 0), (1, 0, 0), (-1, 0, 0)]
AXES_V = [(0, 1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1), (0, 1, 0), (0, 1, 0)]


def origine_face(d, x0, y0, z0, x1, y1, z1):
    return [(x1, y0, z1), (x0, y0, z0), (x0, y1, z1), (x0, y0, z0), (x0, y0, z1), (x1, y0, z0)][d]


def tailles_face(d, x0, y0, z0, x1, y1, z1):
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    return [(dz, dy), (dz, dy), (dx, dz), (dx, dz), (dx, dy), (dx, dy)][d]


class Monde:
    def __init__(self):
        self.blocs = {}        # (x, y, z) -> liste de boîtes
        self.inconnus = {}

    def garder_principal(self):
        """Ne garde que le plus grand groupe de blocs qui se touchent (enlève les repères isolés d'un .schem)."""
        restants, meilleur = set(self.blocs), set()
        while restants:
            depart = restants.pop(); groupe = {depart}; pile = [depart]
            while pile:
                x, y, z = pile.pop()
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            v = (x + dx, y + dy, z + dz)
                            if v in restants: restants.discard(v); groupe.add(v); pile.append(v)
            if len(groupe) > len(meilleur): meilleur = groupe
        enleves = len(self.blocs) - len(meilleur)
        self.blocs = {k: v for k, v in self.blocs.items() if k in meilleur}
        return enleves

    def pose(self, x, y, z, nom, etat=None):
        if isinstance(nom, str) and "[" in nom and etat is None:
            nom, etat = B.lire_etat(nom)
        f = B.forme(nom, etat or {})
        if f is None:
            self.blocs.pop((x, y, z), None); return
        if f == "inconnu":
            self.inconnus[nom] = self.inconnus.get(nom, 0) + 1
            f = B.plein("pierre")
        self.blocs[(x, y, z)] = f

    def ote(self, x, y, z):
        self.blocs.pop((x, y, z), None)

    def a(self, x, y, z):
        return (x, y, z) in self.blocs


def _mat_face(boite, dirnom):
    m = boite[6]
    if isinstance(m, dict): return m.get(dirnom, m["reste"])
    return m


def _est_plein(boites):
    if len(boites) != 1: return False
    b = boites[0]
    if b[:6] != (0, 0, 0, 16, 16, 16): return False
    noms = set(b[6].values()) if isinstance(b[6], dict) else {b[6]}
    return all(not (B.M[n].drapeaux & (B.TRANSLUCIDE | B.PLANTE)) for n in noms)


def _occultant(boites):
    """Bloque le soleil : tout ce qui n'est ni plante, ni translucide, ni très mince."""
    for b in boites:
        noms = set(b[6].values()) if isinstance(b[6], dict) else {b[6]}
        if any(B.M[n].drapeaux & (B.PLANTE | B.TRANSLUCIDE) for n in noms): continue
        vol = (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2])
        if vol >= 16 * 16 * 6: return True
    return False


def _hash(x, y, z):
    n = (x * 374761393 + y * 668265263 + z * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def mailler(monde, soleil=(-0.45, 0.78, 0.43), ordre="couches", rayons_soleil=True, lumiere_blocs=True):
    """Renvoie (matières, faces, bornes). ordre : « couches » (de bas en haut) ou « aucun »."""
    blocs = monde.blocs
    plein = {p for p, b in blocs.items() if _est_plein(b)}
    occlu = {p for p, b in blocs.items() if _occultant(b)}
    eau = {p for p, b in blocs.items() if any((_mat_face(bb, "+y") == "eau") for bb in b)}
    L = soleil; ln = math.sqrt(sum(c * c for c in L)); L = tuple(c / ln for c in L)
    xs = [p[0] for p in blocs]; ys = [p[1] for p in blocs]; zs = [p[2] for p in blocs]
    bmin = (min(xs), min(ys), min(zs)); bmax = (max(xs) + 1, max(ys) + 1, max(zs) + 1)

    # Sources de lumière (centres des blocs qui brillent)
    sources = []
    if lumiere_blocs:
        for p, bb in blocs.items():
            emis = None
            for b in bb:
                noms = set(b[6].values()) if isinstance(b[6], dict) else {b[6]}
                emis = emis or next((n for n in noms if B.M[n].drapeaux & B.EMET), None)
            if emis:
                force = {"elio": .8, "elio_sombre": .6, "lave": 1.0, "citrouille_lanterne": .9, "lanterne": 1.0, "magma": .8, "flamme": .9}.get(emis, .55)
                sources.append(((p[0] + 0.5, p[1] + 0.5, p[2] + 0.5), emis, force))
    grille_sources = {}
    for s in sources:
        k = (int(s[0][0] // 8), int(s[0][1] // 8), int(s[0][2] // 8))
        grille_sources.setdefault(k, []).append(s)

    def dda(ox, oy, oz, dx, dy, dz, ignore, maxd=48.0):
        x, y, z = math.floor(ox), math.floor(oy), math.floor(oz)
        sx = 1 if dx > 0 else -1; sy = 1 if dy > 0 else -1; sz = 1 if dz > 0 else -1
        tdx = abs(1 / dx) if dx else 1e9; tdy = abs(1 / dy) if dy else 1e9; tdz = abs(1 / dz) if dz else 1e9
        tx = ((x + (sx > 0)) - ox) / dx if dx else 1e9
        ty = ((y + (sy > 0)) - oy) / dy if dy else 1e9
        tz = ((z + (sz > 0)) - oz) / dz if dz else 1e9
        t = 0.0
        while t < maxd:
            if (x, y, z) != ignore and (x, y, z) in occlu: return True
            if y > bmax[1] + 1 or y < bmin[1] - 2 or x < bmin[0] - 2 or x > bmax[0] + 2 or z < bmin[2] - 2 or z > bmax[2] + 2: return False
            if tx < ty and tx < tz: x += sx; t = tx; tx += tdx
            elif ty < tz: y += sy; t = ty; ty += tdy
            else: z += sz; t = tz; tz += tdz
        return False

    jitter = [(0, 0, 0), (0.07, 0, 0.05), (-0.06, 0.02, -0.05), (0.03, -0.03, -0.07)]
    cache_soleil = {}

    def soleil_coin(cx, cy, cz, n, centre, propre):
        d = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]
        if d <= 0.02: return 0
        k = (cx, cy, cz, n)
        if k in cache_soleil: return cache_soleil[k]
        px = cx / 16 + (centre[0] / 16 - cx / 16) * 0.12 + n[0] * 0.02
        py = cy / 16 + (centre[1] / 16 - cy / 16) * 0.12 + n[1] * 0.02
        pz = cz / 16 + (centre[2] / 16 - cz / 16) * 0.12 + n[2] * 0.02
        vus = 0
        for j in jitter:
            dx, dy, dz = L[0] + j[0], L[1] + j[1], L[2] + j[2]
            if not dda(px, py, pz, dx, dy, dz, propre): vus += 1
        v = round(vus * 3 / len(jitter))
        cache_soleil[k] = v
        return v

    def lumiere_coin(cx, cy, cz, n):
        p = (cx / 16 + n[0] * 0.3, cy / 16 + n[1] * 0.3, cz / 16 + n[2] * 0.3)
        tot, meilleur, mnom = 0.0, 0.0, None
        k = (int(p[0] // 8), int(p[1] // 8), int(p[2] // 8))
        for ix in (-1, 0, 1):
            for iy in (-1, 0, 1):
                for iz in (-1, 0, 1):
                    for (sp, snom, force) in grille_sources.get((k[0] + ix, k[1] + iy, k[2] + iz), ()):
                        v = (sp[0] - p[0], sp[1] - p[1], sp[2] - p[2])
                        dist = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
                        if dist > 6.5: continue
                        if dist > 0.01 and (v[0] * n[0] + v[1] * n[1] + v[2] * n[2]) / dist < -0.35: continue
                        w = force * max(0.0, 1 - dist / 6.5) ** 2
                        tot += w
                        if w > meilleur: meilleur, mnom = w, snom
        return min(15, int(round(tot * 15))), mnom

    noms_mat = []
    index_mat = {}

    def idx(nom):
        if nom not in index_mat:
            index_mat[nom] = len(noms_mat); noms_mat.append(nom)
        return index_mat[nom]

    faces = []
    for (bx, by, bz), boites in blocs.items():
        est_plein = (bx, by, bz) in plein
        for b in boites:
            x0, y0, z0, x1, y1, z1 = b[:6]
            for d in range(6):
                nom = _mat_face(b, DIRS[d])
                m = B.M[nom]
                n = NORMALES[d]
                au_bord = [x1 == 16, x0 == 0, y1 == 16, y0 == 0, z1 == 16, z0 == 0][d]
                voisin = (bx + n[0], by + n[1], bz + n[2])
                if au_bord and voisin in plein: continue
                if nom == "eau" and voisin in eau and (d != 2 or (bx, by + 1, bz) in eau): continue
                if nom == "eau" and d == 3 and voisin in plein: continue
                # coins
                o = origine_face(d, x0, y0, z0, x1, y1, z1)
                du, dv = tailles_face(d, x0, y0, z0, x1, y1, z1)
                U, V = AXES_U[d], AXES_V[d]
                ox, oy, oz = bx * 16 + o[0], by * 16 + o[1], bz * 16 + o[2]
                coins = []
                for (a, c) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    coins.append((ox + U[0] * du * a + V[0] * dv * c, oy + U[1] * du * a + V[1] * dv * c, oz + U[2] * du * a + V[2] * dv * c))
                centre = (sum(c[0] for c in coins) / 4, sum(c[1] for c in coins) / 4, sum(c[2] for c in coins) / 4)
                # occlusion aux coins (faces au bord d'un bloc plein seulement)
                ao = [3, 3, 3, 3]
                if est_plein or au_bord:
                    base = voisin if au_bord else (bx, by, bz)
                    for i, (a, c) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                        su = 1 if a else -1; sv = 1 if c else -1
                        s1 = (base[0] + U[0] * su, base[1] + U[1] * su, base[2] + U[2] * su) in plein
                        s2 = (base[0] + V[0] * sv, base[1] + V[1] * sv, base[2] + V[2] * sv) in plein
                        cc = (base[0] + U[0] * su + V[0] * sv, base[1] + U[1] * su + V[1] * sv, base[2] + U[2] * su + V[2] * sv) in plein
                        ao[i] = 0 if (s1 and s2) else 3 - (s1 + s2 + cc)
                sol = [3, 3, 3, 3]
                if rayons_soleil and not (m.drapeaux & B.EMET):
                    sol = [soleil_coin(c[0], c[1], c[2], n, centre, (bx, by, bz)) for c in coins]
                lum = [0, 0, 0, 0]; lmat = 255
                if sources and not (m.drapeaux & B.EMET):
                    res = [lumiere_coin(c[0], c[1], c[2], n) for c in coins]
                    lum = [r[0] for r in res]
                    noms_l = [r[1] for r in res if r[1]]
                    if noms_l: lmat = idx(max(set(noms_l), key=noms_l.count))
                    else: lum = [0, 0, 0, 0]
                faces.append([ox, oy, oz, du, dv, d, idx(nom), ao, sol, (bx, by, bz), lmat, lum])

    # ordre d'apparition
    y_min, y_max = bmin[1], bmax[1]
    for f in faces:
        bx, by, bz = f[9]
        if ordre == "couches":
            t = (by - y_min) / max(1, (y_max - y_min))
            f[9] = max(0, min(255, int(t * 200 + _hash(bx, 0, bz) * 50)))
        else:
            f[9] = 0
    bornes = (bmin[0] * 16, bmin[1] * 16, bmin[2] * 16, bmax[0] * 16, bmax[1] * 16, bmax[2] * 16)
    return noms_mat, faces, bornes, L


def ecrire(chemin, monde, **options):
    noms_mat, faces, bornes, L = mailler(monde, **options)
    assert len(noms_mat) < 255, "trop de matières"
    out = bytearray()
    out += b"NVX1" + struct.pack("<BBHI", 1, len(noms_mat), 0, len(faces))
    out += struct.pack("<6h", *bornes)
    out += struct.pack("<3bBI", *(int(round(c * 127)) for c in L), 0, 0)
    for n in noms_mat:
        m = B.M[n]
        out += struct.pack("<3B3BBBB3x", *m.c1, *m.c2, m.motif, m.drapeaux, m.bruit)
    for f in faces:
        ox, oy, oz, du, dv, d, mi, ao, sol, ordre, lmat, lum = f
        aob = ao[0] | ao[1] << 2 | ao[2] << 4 | ao[3] << 6
        sob = sol[0] | sol[1] << 2 | sol[2] << 4 | sol[3] << 6
        lub = lum[0] | lum[1] << 4 | lum[2] << 8 | lum[3] << 12
        out += struct.pack("<3hBBBBBBBBH4x", ox, oy, oz, du, dv, d, mi, aob, sob, ordre, lmat, lub)
    donnees = bytes(out)
    # .nvz : le même format compressé en gzip (GitHub Pages ne compresse pas les fichiers binaires) ;
    # la page le décompresse avec DecompressionStream. mtime=0 : le même monde donne le même fichier.
    if chemin.endswith(".nvz"): donnees = gzip.compress(donnees, 9, mtime=0)
    open(chemin, "wb").write(donnees)
    return {"faces": len(faces), "matieres": len(noms_mat), "octets": len(donnees), "inconnus": monde.inconnus}
