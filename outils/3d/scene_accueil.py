"""Scène d'accueil : l'île de Brise-Voile et l'épave de l'Élio, en blocs, dessinées par ce script (rien du jeu ni d'un tiers).

    python outils/3d/scene_accueil.py            -> assets/3d/accueil.nvz (et les îlots : assets/3d/ilot-*.nvz)

Rejouable : la graine fixe le dessin. Pour changer l'île, modifier les constantes ci-dessous puis relancer.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voxels
from voxels import Monde

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "..", "..", "assets", "3d")
GRAINE = 7


def bruit2(x, z, graine, echelle):
    """Bruit de valeur lissé, sans bibliothèque."""
    def r(i, k):
        n = (i * 374761393 + k * 668265263 + graine * 982451653) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    x, z = x / echelle, z / echelle
    xi, zi = math.floor(x), math.floor(z); fx, fz = x - xi, z - zi
    l = lambda a, b, t: a + (b - a) * t * t * (3 - 2 * t)
    return l(l(r(xi, zi), r(xi + 1, zi), fx), l(r(xi, zi + 1), r(xi + 1, zi + 1), fx), fz)


def ile(m, cx, cy, cz, rayon, profondeur, rnd, graine, herbe="grass_block", cristaux=True, minerais=True):
    """Une île flottante : dessus herbeux, dessous en cône irrégulier. Renvoie la hauteur du dessus par colonne."""
    dessus = {}
    R = int(rayon + 4)
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            a = math.atan2(z, x)
            bord = rayon * (0.78 + 0.32 * bruit2(math.cos(a) * 3 + 5, math.sin(a) * 3 + 5, graine, 1.3))
            d = math.hypot(x, z)
            if d > bord: continue
            t = d / bord
            relief = int(round(bruit2(x, z, graine + 1, 7) * 2.4 - t * 1.2))
            fond = int(profondeur * (1 - t ** 1.5) * (0.45 + 0.75 * bruit2(x, z, graine + 2, 4)) + 3 * bruit2(x, z, graine + 9, 2)) + 2
            haut = cy + relief
            dessus[(cx + x, cz + z)] = haut
            for y in range(haut - fond, haut + 1):
                prof = haut - y
                if prof == 0: n = herbe
                elif prof <= 1 + int(bruit2(x, z, graine + 3, 3) * 2.2): n = "dirt"
                else:
                    n = "stone" if prof < fond * 0.7 else ("cobbled_deepslate" if rnd.random() < .7 else "stone")
                    if prof < 6 and rnd.random() < .25: n = "dirt"
                    k = rnd.random()
                    if minerais and prof > 4:
                        if k < 0.025: n = "coal_ore"
                        elif k < 0.035: n = "iron_ore"
                        elif k < 0.04: n = "lapis_ore"
                        elif k < 0.08: n = "andesite"
                        elif k < 0.11: n = "gravel"
                m.pose(cx + x, y, cz + z, n)
            # stalactites d'élio et racines sous l'île
            if cristaux and t < 0.6 and rnd.random() < 0.03:
                base = haut - fond - 1
                for k in range(rnd.randint(2, 5)):
                    m.pose(cx + x, base - k, cz + z, "elio" if k < 2 or rnd.random() < .6 else "elio_sombre")
            elif t > 0.55 and rnd.random() < 0.035:
                base = haut - fond - 1
                for k in range(rnd.randint(2, 7)):
                    m.pose(cx + x, base - k, cz + z, "racine")
    return dessus


def arbre(m, x, y, z, rnd, h=None, feuilles="oak_leaves", tronc="oak_log", ronce=False):
    h = h or rnd.randint(5, 7)
    for k in range(h): m.pose(x, y + k, z, tronc + "[axis=y]")
    top = y + h
    for dy in range(-2, 2):
        r = 2.6 if dy < 0 else 1.7 if dy == 0 else 1.1
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if dx * dx + dz * dz <= r * r + (0.5 if rnd.random() < .5 else 0) and not (dx == 0 and dz == 0 and dy < 0):
                    if not m.a(x + dx, top + dy, z + dz): m.pose(x + dx, top + dy, z + dz, feuilles)
    if ronce:
        for k in range(1, h - 1):
            for (dx, dz) in ((1, 0), (0, 1), (-1, 0)):
                if rnd.random() < .45: m.pose(x + dx, y + k, z + dz, "ronce")
            if rnd.random() < .3: m.pose(x + 1, y + k, z + 1, "baie")


def epave(m, ox, oy, oz, rnd, sol=None):
    """L'Élio échoué, dans l'axe est-ouest : la poupe enfoncée dans l'île, la proue relevée au-dessus du vide.
    Coque en marches (pas de rotation : des lignes nettes), château arrière éclairé d'élio, mât de misaine debout
    et voile déchirée, grand mât brisé couché dans l'herbe, brèche au flanc d'où sortent des éclats d'élio."""
    L, W, H = 27, 9, 6

    def demi(x, y):
        u = (x - L * 0.38) / (L * 0.64)
        k = 1.0 if x > L * 0.38 else 0.35
        w = (W / 2) * math.sqrt(max(0.0, 1 - u * u * k))
        return w * (0.38 + 0.62 * min(1.0, max(0.0, (y + 0.5) / H)) ** 0.6)

    def leve(x):  # la proue se relève : une marche tous les 4 blocs passé le milieu
        return max(0, (x - 12) // 4)

    poses = {}
    def pose(x, y, z, n): poses[(ox + x, oy + y + leve(x), oz + z)] = n

    for x in range(L):
        for y in range(0, H + 1):
            hw = demi(x, y)
            for z in range(-W // 2 - 1, W // 2 + 2):
                if abs(z) > hw + 0.15: continue
                bord = abs(z) > hw - 1.0 or y == 0
                if y == H:
                    if bord: pose(x, y, z, "garde_corps_x" if abs(z) > 0 else "coque_claire")
                    continue
                if y == H - 1 and not bord: pose(x, y, z, "pont"); continue
                if bord: pose(x, y, z, "coque" if (y + x // 6) % 3 else "coque_claire")
    # château arrière (poupe, x < 6) : cabine avec hublots d'élio, pont supérieur et garde-corps
    for x in range(0, 6):
        hw = int(demi(x, H))
        for y in range(H, H + 3):
            for z in range(-hw, hw + 1):
                mur = abs(z) == hw or x == 0 or x == 5
                if y < H + 2 and mur: pose(x, y, z, "hublot" if (y == H + 1 and abs(z) == hw and x in (2, 3)) else "coque")
                if y == H + 2: pose(x, y, z, "pont" if abs(z) < hw else "garde_corps_x")
    pose(0, H + 3, 0, "lanterne_elio")
    # beaupré et figure de proue (un cœur d'élio)
    for k in range(7): poses[(ox + L - 1 + k, oy + H + leve(L - 1), oz)] = "mat_couche_x"
    pose(L - 1, H, 0, "elio")
    # mât de misaine debout, vergues, voile déchirée
    xm = 18
    for y in range(H, H + 16): pose(xm, y, 0, "mat")
    for z in range(-5, 6): pose(xm, H + 14, z, "mat_couche_z"); pose(xm, H + 7, z, "mat_couche_z")
    for y in range(H + 8, H + 14):
        for z in range(-5, 6):
            trou = rnd.random() < (0.08 if y > H + 10 else 0.22) or (z > 1 and y < H + 10) or (z > 3 and y < H + 12)
            if not trou: pose(xm + 1, y, z, "toile_voile" if (y + z) % 5 else "toile_ombre")
    # grand mât brisé : un moignon sur le pont, le reste couché dans l'herbe le long de la coque
    for y in range(H, H + 5): pose(10, y, 0, "mat")
    if sol:
        for k in range(12):
            x, z = ox + 6 - k // 4, oz + W // 2 + 3 + k
            if (x, z) in sol: poses[(x, sol[(x, z)] + 1, z)] = "mat_couche_z"
        for z in range(-4, 5):
            x, zz = ox + 3, oz + W // 2 + 8 + z // 3
    # brèche au flanc sud et éclats d'élio qui en sortent
    for (x, y, z) in list(poses):
        lx, ly, lz = x - ox, y - oy - leve(x - ox), z - oz
        if math.dist((lx, ly, lz), (13, 2.5, W / 2)) < 2.8: del poses[(x, y, z)]
    for (x, y, z) in ((13, 1, 3), (12, 2, 3), (14, 1, 2), (13, 3, 2)):
        poses[(ox + x, oy + y + leve(x), oz + z)] = "eclat_elio" if y < 3 else "elio"
    for (x, y, z), n in poses.items(): m.pose(x, y, z, n)
    return leve


def camp(m, dessus, rnd, x0, z0):
    def sol(x, z): return dessus.get((x, z))
    # deux tentes en toile de voile
    for (tx, tz, larg) in ((x0, z0, 5), (x0 + 7, z0 - 5, 4)):
        y = sol(tx, tz)
        if y is None: continue
        for k in range(larg):
            for h in range(3):
                for s in (-1, 1):
                    xx = tx + s * (2 - h)
                    m.pose(xx, y + 1 + h, tz + k, "toile_voile" if (k + h) % 4 else "toile_ombre")
        m.pose(tx, y + 4, tz - 1, "corde"); m.pose(tx, y + 4, tz + larg, "corde")
    # caisses de survie, tonneaux, lanterne
    for (dx, dz, n) in ((3, 7, "chest[facing=west]"), (4, 7, "barrel"), (4, 8, "barrel"), (-3, 6, "barrel"), (-4, 6, "chest[facing=north]")):
        y = sol(x0 + dx, z0 + dz)
        if y is not None: m.pose(x0 + dx, y + 1, z0 + dz, n)
    y = sol(x0 + 1, z0 + 9)
    if y is not None:
        m.pose(x0 + 1, y + 1, z0 + 9, "oak_fence"); m.pose(x0 + 1, y + 2, z0 + 9, "oak_fence"); m.pose(x0 + 1, y + 3, z0 + 9, "lanterne")
    # feu de camp : pierres et braises
    fx, fz = x0 + 3, z0 + 3
    y = sol(fx, fz)
    if y is not None:
        for (dx, dz) in ((-1, 0), (1, 0), (0, -1), (0, 1)): m.pose(fx + dx, y + 1, fz + dz, "cobblestone_slab[type=bottom]")
        m.pose(fx, y + 1, fz, "lava"); m.pose(fx, y + 2, fz, "torch")


def principale():
    rnd = random.Random(GRAINE)
    m = Monde()
    dessus = ile(m, 0, 0, 0, 21, 24, rnd, GRAINE)
    # mare et cascade qui tombe dans le vide, côté sud
    mare = [(-6, 12), (-7, 12), (-6, 13), (-7, 13), (-8, 13), (-6, 14), (-7, 14), (-5, 13)]
    for (x, z) in mare:
        if (x, z) in dessus:
            y = dessus[(x, z)]; m.pose(x, y, z, "water[level=0]"); m.pose(x, y - 1, z, "sand")
    z = 14
    while (-6, z) in dessus: z += 1
    yb = dessus.get((-6, z - 1), 0)
    for zz in range(15, z): m.pose(-6, dessus.get((-6, zz), yb), zz, "water[level=0]")
    for k in range(0, 34): m.pose(-6, yb - k, z, "water[level=8]")
    # sentier de terre battue du camp à l'épave
    for k in range(18):
        x, zz = -6 + k, 4 + int(math.sin(k / 3) * 1.5)
        if (x, zz) in dessus and rnd.random() < .85: m.pose(x, dessus[(x, zz)], zz, "coarse_dirt" if rnd.random() < .6 else "gravel")
    # arbres et ronces
    for (x, z, h, ronce) in ((-13, 6, 7, True), (-6, 13, 6, False), (12, -12, 6, True), (-15, -2, 5, False), (5, 14, 5, True)):
        if (x, z) in dessus: arbre(m, x, dessus[(x, z)] + 1, z, rnd, h, ronce=ronce)
    for _ in range(70):
        x, z = rnd.randint(-19, 19), rnd.randint(-19, 19)
        if (x, z) not in dessus or m.a(x, dessus[(x, z)] + 1, z): continue
        y = dessus[(x, z)] + 1; k = rnd.random()
        if k < .3: m.pose(x, y, z, "ronce"); rnd.random() < .5 and m.pose(x, y + 1, z, "baie")
        elif k < .55: m.pose(x, y, z, "short_grass")
        elif k < .65: m.pose(x, y, z, rnd.choice(["poppy", "dandelion", "azure_bluet", "allium"]))
        elif k < .68: m.pose(x, y, z, "eclat_elio")
        elif k < .8: m.pose(x, y, z, "fern")
    # l'épave, plantée dans le flanc est de l'île
    epave(m, 2, -2, -1, rnd, dessus)
    for _ in range(8):
        x, z = rnd.randint(4, 16), rnd.randint(2, 10)
        if (x, z) in dessus and not m.a(x, dessus[(x, z)] + 1, z): m.pose(x, dessus[(x, z)] + 1, z, "eclat_elio")
    camp(m, dessus, rnd, -8, 2)
    return m


def ilot(graine, rayon, prof, deco):
    rnd = random.Random(graine); m = Monde()
    d = ile(m, 0, 0, 0, rayon, prof, rnd, graine, minerais=False)
    if deco == "arbre":
        arbre(m, 0, d.get((0, 0), 0) + 1, 0, rnd, 5, ronce=True)
    elif deco == "cristaux":
        for (x, z) in d:
            if rnd.random() < .18: m.pose(x, d[(x, z)] + 1, z, "eclat_elio")
        m.pose(0, d.get((0, 0), 0) + 1, 0, "elio"); m.pose(0, d.get((0, 0), 0) + 2, 0, "elio")
    elif deco == "caisse":
        m.pose(0, d.get((0, 0), 0) + 1, 0, "chest[facing=south]"); m.pose(1, d.get((1, 0), 0) + 1, 0, "barrel")
    return m


def ile_en_l():
    """L'île de départ d'origine, en L : 3 couches, un chêne au bout d'une branche, un coffre au bout de l'autre."""
    m = Monde(); rnd = random.Random(3)
    for x in range(6):
        for z in range(6):
            if x >= 3 and z >= 3: continue
            for y in range(3): m.pose(x, y, z, "grass_block" if y == 2 else "dirt")
    arbre(m, 4, 3, 1, rnd, h=5)
    m.pose(1, 3, 4, "chest[facing=south]")
    return m


def pont_du_camp():
    """Le plancher où attendent les naufragés : planches d'épave, tonneaux, deux lanternes, une voile tendue au fond (z = 0)."""
    m = Monde(); rnd = random.Random(5)
    L, P = 30, 7
    for x in range(L):
        for z in range(P):
            m.pose(x, 0, z, "spruce_planks" if (x * 7 + z * 3) % 11 else "pont")
        m.pose(x, -1, P - 1, "spruce_log[axis=x]"); m.pose(x, -1, 0, "spruce_log[axis=x]")
    # poteaux au fond, voile tendue entre eux
    for x in (1, 10, 19, 28):
        for y in range(1, 6): m.pose(x, y, 0, "spruce_fence")
    for x in (1, 28): m.pose(x, 6, 0, "lanterne")
    # voile déchirée (c'est Brise-Voile) : pleine en haut, effilochée en bas, un cordage tendu au-dessus
    for x in range(2, 28):
        if x not in (10, 19): m.pose(x, 6, 0, "corde_x")
        for y in range(3, 6):
            garde = {5: .93, 4: .72, 3: .42}[y]
            if rnd.random() < garde and x not in (10, 19): m.pose(x, y, 0, "toile_voile" if (x * 3 + y) % 7 else "toile_ombre")
    for (x, z, n) in ((3, 1, "barrel"), (4, 1, "barrel"), (3, 2, "chest[facing=south]"), (25, 1, "barrel"), (26, 1, "chest[facing=south]"),
                      (14, 1, "barrel"), (15, 1, "spruce_slab[type=bottom]")):
        m.pose(x, 1, z, n)
    m.pose(4, 2, 1, "barrel")
    return m

if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    print("accueil", voxels.ecrire(os.path.join(SORTIE, "accueil.nvz"), principale(), ordre="aucun"))
    for nom, (g, r, p, deco) in {"ilot-a": (11, 6, 9, "arbre"), "ilot-b": (12, 4.5, 7, "cristaux"), "ilot-c": (13, 3.5, 5, "caisse")}.items():
        print(nom, voxels.ecrire(os.path.join(SORTIE, nom + ".nvz"), ilot(g, r, p, deco), ordre="aucun"))
    os.makedirs(os.path.join(SORTIE, "iles"), exist_ok=True)
    print("île en L", voxels.ecrire(os.path.join(SORTIE, "iles", "ILE_L.nvz"), ile_en_l()))
    print("pont du camp", voxels.ecrire(os.path.join(SORTIE, "camp.nvz"), pont_du_camp(), ordre="aucun"))
