"""Convertit les mobs du bestiaire (modèles du pack de ressources nemelio-pack, dessinés par nos scripts) pour le moteur 3D du site.

    python outils/3d/mobs.py <dossier du dépôt nemelio-skyblock>

Lit la liste des mobs et de leurs parties dans plugins/nemelio-bestiaire/.../config.yml, puis les modèles et textures
dans pack/nemelio-pack/assets/nemelio/. Sortie : assets/3d/modeles/mob_<id>.json et .png, même format que modeles.py
(un seul os, sans animation : le site les fait respirer). Les parties « plein » (yeux, braises) restent en pleine lumière.
"""
import json, math, os, sys
import yaml
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "..", "..", "assets", "3d", "modeles")
DIRS = {"east": 0, "west": 1, "up": 2, "down": 3, "south": 4, "north": 5}
sys.path.insert(0, ICI)
from modeles import coins


def tourner(p, origine, axe, angle):
    a = math.radians(angle); c, s = math.cos(a), math.sin(a)
    x, y, z = p[0] - origine[0], p[1] - origine[1], p[2] - origine[2]
    if axe == "x": y, z = y * c - z * s, y * s + z * c
    elif axe == "y": x, z = x * c + z * s, -x * s + z * c
    else: x, y = x * c - y * s, x * s + y * c
    return [x + origine[0], y + origine[1], z + origine[2]]


def convertir(racine, ident, mob):
    base = os.path.join(racine, "pack", "nemelio-pack", "assets", "nemelio")
    parties = [p for p in mob.get("parties", []) if not p["modele"].endswith("_blanc")]
    modeles = []
    for p in parties:
        nom = p["modele"].split(":", 1)[1]
        modeles.append((json.load(open(os.path.join(base, "models", nom + ".json"), encoding="utf-8")), bool(p.get("plein"))))
    # planche des textures (16 × 16 chacune, cellules de 18 px bordées)
    textures = []
    for m, _ in modeles:
        for v in m.get("textures", {}).values():
            if not v.startswith("#") and v not in textures: textures.append(v)
    col = 7; AW = 128; AH = 1 << max(4, (18 * ((len(textures) + col - 1) // col)) - 1).bit_length()
    planche = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); places = {}
    for i, t in enumerate(textures):
        im = Image.open(os.path.join(base, "textures", t.split(":", 1)[1] + ".png")).convert("RGBA").crop((0, 0, 16, 16))
        x, y = 1 + (i % col) * 18, 1 + (i // col) * 18
        planche.paste(im.resize((18, 18), Image.NEAREST), (x - 1, y - 1)); planche.paste(im, (x, y)); places[t] = (x, y)
    pos, uv, info = [], [], []
    for m, plein in modeles:
        refs = m.get("textures", {})
        for el in m.get("elements", []):
            f, t = el["from"], el["to"]
            for face, fd in el.get("faces", {}).items():
                ref = fd.get("texture", "").lstrip("#")
                tex = refs.get(ref)
                while tex and tex.startswith("#"): tex = refs.get(tex[1:])
                if not tex or tex not in places: continue
                pts = coins(f, t, face)
                if "rotation" in el:
                    r = el["rotation"]; pts = [tourner(p, r["origin"], r["axis"], r["angle"]) for p in pts]
                # le mob regarde le sud dans le pack ; on le tourne vers le nord comme les .bbmodel, autour de (8, 0, 8)
                pts = [[8 - p[0], p[1], 8 - p[2]] for p in pts]
                u1, v1, u2, v2 = fd.get("uv", [0, 0, 16, 16])
                U = [[u1, v1], [u2, v1], [u2, v2], [u1, v2]]
                k = (fd.get("rotation", 0) // 90) % 4
                U = U[k:] + U[:k]
                px, py = places[tex]
                U = [[(px + u) / AW, (py + v) / AH] for u, v in U]
                d = DIRS[face]; d = {0: 1, 1: 0, 4: 5, 5: 4}.get(d, d)
                for i in (0, 1, 2, 0, 2, 3):
                    pos.extend(round(c, 3) for c in pts[i]); uv.extend(round(c, 5) for c in U[i]); info.extend([d, 0, 1 if plein else 0, 0])
    sortie = {"nom": "mob_" + ident, "os": [{"nom": "corps", "p": -1, "o": [0, 0, 0], "r": [0, 0, 0]}], "pos": pos, "uv": uv, "info": info,
              "animations": [], "echelle": mob.get("modele-echelle", 1.0) * (mob.get("echelle", 1.0) if mob.get("modele-echelle") is None else 1)}
    os.makedirs(SORTIE, exist_ok=True)
    json.dump(sortie, open(os.path.join(SORTIE, "mob_" + ident + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    planche.save(os.path.join(SORTIE, "mob_" + ident + ".png"), optimize=True)
    return len(pos) // 3


if __name__ == "__main__":
    racine = sys.argv[1]
    cfg = yaml.safe_load(open(os.path.join(racine, "plugins", "nemelio-bestiaire", "src", "main", "resources", "config.yml"), encoding="utf-8"))
    for ident, mob in cfg["mobs"].items():
        if not mob.get("parties"): print(ident, "sans modèle"); continue
        try: print(ident, convertir(racine, ident, mob), "sommets")
        except FileNotFoundError as e: print(ident, "manque", e.filename)
