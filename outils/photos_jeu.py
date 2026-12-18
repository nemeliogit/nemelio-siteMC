"""Photos du jeu pour le site, tirées des captures en jeu (PNG 1920 x 1080).

Usage : python outils/photos_jeu.py "<dossier des captures>"
Les captures restent hors du dépôt (dossier instagram\\Captures du PC du propriétaire) ; seules les
WebP réduites sont versionnées dans assets/img/jeu/. Chaque entrée de PHOTOS donne la capture,
le cadrage (fraction x, y du centre gardé), le rapport largeur/hauteur et les largeurs à produire.
Pour changer une photo : remplacer le nom de la capture ici, relancer, puis python outils/construire.py.
"""
import os, sys
from PIL import Image

R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SORTIE = os.path.join(R, "assets", "img", "jeu")
QUALITE = 74

#  nom                       capture                    centre (x, y)  rapport      largeurs
PHOTOS = [
    ("chateau-crepuscule",   "2026-12-17_23.45.34.png", (.5, .5),      16 / 9,      (640, 1280, 1920)),
    ("brise-voile-village",  "2026-12-17_23.42.05.png", (.5, .55),     1200 / 631,  (640, 1200)),
    ("camp-naufrages",       "2026-12-17_23.43.15.png", (.5, .5),      640 / 336,   (640,)),
    ("village-pnj",          "2026-12-17_23.44.52.png", (.42, .62),    640 / 336,   (640,)),
    ("salle-chateau",        "2026-12-17_23.41.22.png", (.5, .45),     640 / 336,   (640,)),
    ("seigneur-du-seuil",    "2026-12-17_23.47.41.png", (.5, .42),     640 / 336,   (640,)),
]

def recadrer(im, centre, rapport):
    l, h = im.size
    if l / h > rapport:                      # trop large : on coupe les côtés
        nl = round(h * rapport); x = min(max(round(centre[0] * l - nl / 2), 0), l - nl)
        return im.crop((x, 0, x + nl, h))
    nh = round(l / rapport); y = min(max(round(centre[1] * h - nh / 2), 0), h - nh)
    return im.crop((0, y, l, y + nh))

def main(dossier):
    os.makedirs(SORTIE, exist_ok=True)
    for nom, capture, centre, rapport, largeurs in PHOTOS:
        im = recadrer(Image.open(os.path.join(dossier, capture)).convert("RGB"), centre, rapport)
        for w in largeurs:
            h = round(w / rapport)
            f = os.path.join(SORTIE, f"{nom}-{w}.webp")
            im.resize((w, h), Image.LANCZOS).save(f, "WEBP", quality=QUALITE, method=6)
            print(f"{os.path.relpath(f, R)}  {w}x{h}  {os.path.getsize(f) // 1024} Ko")

if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
