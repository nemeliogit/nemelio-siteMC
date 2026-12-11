"""Convertit les modèles animés du jeu (.bbmodel de nemelio-skyblock, dessinés par nos scripts) pour le moteur 3D du site.

    python outils/3d/modeles.py <dossier des .bbmodel> [noms…]

Sortie : assets/3d/modeles/<nom>.json (os, sommets, animations) et <nom>.png (toutes les textures du modèle sur une planche).
Mêmes conventions que la visionneuse de nemelio-skyblock (scripts/modeles/apercu) : os placés à leur origine, ordre ZYX,
modèle tourné vers le nord (le moteur le retourne). Un os dont le nom commence par glow_ reste en pleine lumière.
"""
import base64, io, json, math, os, sys
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "..", "..", "assets", "3d", "modeles")
DIRS = {"east": 0, "west": 1, "up": 2, "down": 3, "south": 4, "north": 5}
INTERP = {"catmullrom": 0, "linear": 1, "step": 2}


def coins(f, t, face):
    (x1, y1, z1), (x2, y2, z2) = f, t
    return {
        "north": [[x2, y2, z1], [x1, y2, z1], [x1, y1, z1], [x2, y1, z1]], "south": [[x1, y2, z2], [x2, y2, z2], [x2, y1, z2], [x1, y1, z2]],
        "east": [[x2, y2, z2], [x2, y2, z1], [x2, y1, z1], [x2, y1, z2]], "west": [[x1, y2, z1], [x1, y2, z2], [x1, y1, z2], [x1, y1, z1]],
        "up": [[x1, y2, z1], [x2, y2, z1], [x2, y2, z2], [x1, y2, z2]], "down": [[x1, y1, z2], [x2, y1, z2], [x2, y1, z1], [x1, y1, z1]],
    }[face]


def rot_zyx(p, o, r):
    """Tourne p autour de o (degrés, ordre ZYX comme Blockbench : M = Rz·Ry·Rx)."""
    x, y, z = p[0] - o[0], p[1] - o[1], p[2] - o[2]
    a, b, c = (math.radians(v) for v in r)
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
    x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
    return [x + o[0], y + o[1], z + o[2]]


def planche(textures):
    """Toutes les textures sur une image : la première (skin, 64 × 64) à gauche, les petites à droite, bordées d'un pixel."""
    imgs = [Image.open(io.BytesIO(base64.b64decode(t["source"].split(",", 1)[1]))).convert("RGBA") for t in textures]
    W0, H0 = imgs[0].size
    places = [(0, 0)]
    if len(imgs) == 1:
        return imgs[0], places, (W0, H0)
    x, y, hmax = W0 + 1, 1, 0
    largeur = W0 + 1 + 3 * 18
    for im in imgs[1:]:
        w, h = im.size
        if x + w + 1 > largeur: x, y = W0 + 1, y + hmax + 2; hmax = 0
        places.append((x, y)); x += w + 2; hmax = max(hmax, h)
    W = 1 << (largeur - 1).bit_length(); H = max(H0, y + hmax + 1); H = 1 << (H - 1).bit_length()
    at = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for im, (px, py) in zip(imgs, places):
        if (px, py) != (0, 0):  # bord étiré d'un pixel contre les fuites
            w, h = im.size
            at.paste(im.resize((w + 2, h + 2), Image.NEAREST), (px - 1, py - 1))
        at.paste(im, (px, py))
    return at, places, (W, H)


def convertir(chemin, nom):
    d = json.load(open(chemin, encoding="utf-8"))
    at, places, (AW, AH) = planche(d["textures"])
    tex = d["textures"]
    par_uuid = {e["uuid"]: e for e in d["elements"]}
    os_, pos, uv, info = [], [], [], []

    def r3(v): return round(v, 3)

    def bati(g, parent, origine_parent, lueur):
        i = len(os_)
        o = g.get("origin", [0, 0, 0])
        glow = lueur or g["name"].startswith("glow_")
        os_.append({"nom": g["name"], "p": parent, "o": [r3(o[k] - origine_parent[k]) for k in range(3)], "r": [r3(v) for v in g.get("rotation", [0, 0, 0])]})
        for c in g.get("children", []):
            if isinstance(c, str):
                el = par_uuid.get(c)
                if not el or el.get("visibility") is False: continue
                gonfle = el.get("inflate", 0)
                f = [el["from"][k] - gonfle - o[k] for k in range(3)]
                t = [el["to"][k] + gonfle - o[k] for k in range(3)]
                eo = [el.get("origin", o)[k] - o[k] for k in range(3)]
                er = el.get("rotation", [0, 0, 0])
                em = 1 if (glow or el.get("light_emission")) else 0
                for face, fd in el["faces"].items():
                    ti = fd.get("texture")
                    if ti is None or ti is False: continue
                    pts = coins(f, t, face)
                    if any(er): pts = [rot_zyx(p, eo, er) for p in pts]
                    u1, v1, u2, v2 = fd["uv"]
                    T = tex[int(ti)]; sx = T["width"] / T.get("uv_width", T["width"]); sy = T["height"] / T.get("uv_height", T["height"])
                    px, py = places[int(ti)]
                    U = [[u1, v1], [u2, v1], [u2, v2], [u1, v2]]
                    U = [[(px + u * sx) / AW, (py + v * sy) / AH] for u, v in U]
                    for k in (0, 1, 2, 0, 2, 3):
                        pos.extend(r3(c) for c in pts[k]); uv.extend(round(c, 5) for c in U[k]); info.extend([DIRS[face], i, em, 0])
            else:
                bati(c, i, o, glow)

    for g in d["outliner"]:
        if isinstance(g, dict): bati(g, -1, [0, 0, 0], False)
    assert len(os_) <= 48, f"{nom} : trop d'os ({len(os_)})"

    anims = []
    for a in d.get("animations", []):
        pistes = {}
        for an in a.get("animators", {}).values():
            if an.get("type", "bone") != "bone": continue
            p = {}
            for k in an.get("keyframes", []):
                c = {"rotation": "r", "position": "p", "scale": "s"}.get(k["channel"])
                if not c: continue
                dp = k["data_points"][0]
                try: v = [float(dp.get(x, 0)) for x in "xyz"]
                except ValueError: continue
                p.setdefault(c, []).append([r3(k["time"]), *(r3(x) for x in v), INTERP.get(k.get("interpolation"), 1)])
            for c in p: p[c].sort(key=lambda q: q[0])
            if p: pistes[an["name"]] = p
        anims.append({"nom": a["name"], "duree": r3(float(a.get("length", 1))), "boucle": a.get("loop") == "loop", "pistes": pistes})

    os.makedirs(SORTIE, exist_ok=True)
    sortie = {"nom": nom, "os": os_, "pos": pos, "uv": uv, "info": info, "animations": anims}
    open(os.path.join(SORTIE, nom + ".json"), "w", encoding="utf-8").write(json.dumps(sortie, ensure_ascii=False, separators=(",", ":")))
    at.save(os.path.join(SORTIE, nom + ".png"), optimize=True)
    xs = pos[0::3]; ys = pos[1::3]
    return {"os": len(os_), "sommets": len(pos) // 3, "animations": [a["nom"] for a in anims], "atlas": (AW, AH)}


if __name__ == "__main__":
    dossier = sys.argv[1]
    noms = sys.argv[2:] or sorted(f[:-8] for f in os.listdir(dossier) if f.endswith(".bbmodel"))
    for n in noms:
        print(n, convertir(os.path.join(dossier, n + ".bbmodel"), n))
