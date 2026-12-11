"""Image de partage 1200 x 630 (Open Graph) : ciel, île, logo. python outils/generer_partage.py"""
import os, random
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 1200, 630
img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
haut, milieu, bas = (14, 22, 38), (27, 42, 68), (91, 63, 59)
for y in range(H):
    t = y / H
    c = [int(haut[i] + (milieu[i] - haut[i]) * t / .6) for i in range(3)] if t < .6 else [int(milieu[i] + (bas[i] - milieu[i]) * (t - .6) / .4) for i in range(3)]
    d.line([(0, y), (W, y)], fill=tuple(c))
rnd = random.Random(4)
for _ in range(160):
    x, y = rnd.randrange(W), int(rnd.random() ** 1.6 * H * .8); s = 2 if rnd.random() < .12 else 1
    d.rectangle([x, y, x + s, y + s], fill=(237, 227, 204) if rnd.random() > .08 else (157, 240, 230))
ile = Image.open(os.path.join(R, "assets/img/scene/ile.png")).convert("RGBA")
ile = ile.resize((int(ile.width * 590 / ile.height), 590), Image.LANCZOS)
img.paste(ile, (W - ile.width - 30, 20), ile)
logo = Image.open(os.path.join(R, "assets/img/logo-horizontal.png")).convert("RGBA")
logo = logo.resize((logo.width * 4 // 4 * 1, logo.height), Image.NEAREST)
f = 600 / logo.width; logo = logo.resize((600, int(logo.height * f)), Image.NEAREST)
img.paste(logo, (60, 170), logo)
img.save(os.path.join(R, "assets/img/partage.png"), optimize=True)
print("partage.png", os.path.getsize(os.path.join(R, "assets/img/partage.png")))
