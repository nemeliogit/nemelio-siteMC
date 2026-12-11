"""Bannières des sites de vote (468x60 et 728x90) : python outils/generer_bannieres.py -> docs/vote/"""
import os, random
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
POLICE = os.path.join(R, "assets/fonts/silkscreen-latin-700-normal.woff2")
def banniere(W, H, nom):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(14 + 40 * t), int(22 + 30 * t), int(38 + 30 * t)))
    rnd = random.Random(W)
    for _ in range(W // 6):
        x, y = rnd.randrange(W), rnd.randrange(H); d.point((x, y), fill=(237, 227, 204) if rnd.random() > .1 else (157, 240, 230))
    emb = Image.open(os.path.join(R, "assets/img/embleme-512.png")).convert("RGBA").resize((H - 8, H - 8), Image.LANCZOS)
    img.paste(emb, (6, 4), emb)
    ile = Image.open(os.path.join(R, "assets/img/scene/ile.png")).convert("RGBA")
    ile = ile.resize((int(ile.width * (H * 1.5) / ile.height), int(H * 1.5)), Image.LANCZOS)
    img.paste(ile, (W - ile.width + int(ile.width * .12), -int(H * .12)), ile)
    grand = ImageFont.truetype(POLICE, int(H * .36)); petit = ImageFont.truetype(POLICE, int(H * .2))
    x = H + 8
    d.text((x + 2, int(H * .14) + 2), "NEMELIO", font=grand, fill=(28, 23, 18))
    d.text((x, int(H * .14)), "NEMELIO", font=grand, fill=(242, 203, 126))
    d.text((x, int(H * .6)), "SKYBLOCK AUX DONJONS UNIQUES", font=petit, fill=(157, 240, 230))
    d.rectangle([0, 0, W - 1, H - 1], outline=(156, 122, 69), width=2)
    img.save(os.path.join(R, "docs/vote", nom)); print(nom)
banniere(468, 60, "banniere-468x60.png"); banniere(728, 90, "banniere-728x90.png")
