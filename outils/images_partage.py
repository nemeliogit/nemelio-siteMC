"""Images de partage 1200 x 630 (Open Graph) d'une page, depuis les captures en jeu : python outils/images_partage.py (Pillow)."""
import os
from PIL import Image, ImageDraw
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
W, H = 1200, 630
SOURCES = {"serveur": "chateau-crepuscule-1920", "village": "brise-voile-village-1200"}
os.makedirs(os.path.join(R, "assets/img/partage"), exist_ok=True)
logo = Image.open(os.path.join(R, "assets/img/logo-horizontal.png")).convert("RGBA")
logo = logo.resize((470, round(logo.height * 470 / logo.width)), Image.LANCZOS)
voile = Image.new("L", (1, H))
for y in range(H): voile.putpixel((0, y), int(245 * max(0, (y / H - .3) / .7)))
for nom, source in SOURCES.items():
    im = Image.open(os.path.join(R, "assets/img/jeu", source + ".webp")).convert("RGB")
    f = max(W / im.width, H / im.height); im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((x, y, x + W, y + H))
    im.paste(Image.new("RGB", (W, H), (14, 18, 32)), (0, 0), voile.resize((W, H)))
    im.paste(logo, (56, H - logo.height - 44), logo)
    im.save(os.path.join(R, f"assets/img/partage/{nom}.jpg"), quality=84, progressive=True)
    print("écrit", nom)
