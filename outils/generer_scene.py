"""Dessine les images de la scène d'accueil (île flottante, épave de l'Élio, îlots).

Rendu isométrique « en blocs », dessiné entièrement par ce script (aucune texture
du jeu ni d'un autre serveur). Rejouable : python outils/generer_scene.py
Sortie : assets/img/scene/*.webp (+ .png de secours pour les cartes de partage).
"""
import math, random, os
from PIL import Image, ImageDraw, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "..", "assets", "img", "scene")
os.makedirs(SORTIE, exist_ok=True)

COS = math.cos(math.radians(30))

# Matières : (dessus, côté +x, côté +y) ; trois tons au plus, lumière d'en haut à gauche.
def teintes(hexa, dessus=1.0, gauche=0.78, droite=0.62):
    r, g, b = int(hexa[1:3], 16), int(hexa[3:5], 16), int(hexa[5:7], 16)
    f = lambda k: (min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)))
    return f(dessus), f(gauche), f(droite)

MATIERES = {
    "herbe": ("#6FAE4A", "#7A5634"),   # dessus herbe, côtés terre
    "terre": ("#7A5634", "#7A5634"),
    "pierre": ("#7C7A76", "#7C7A76"),
    "pierre2": ("#5F5D5A", "#5F5D5A"),
    "ronce": ("#2F4527", "#2F4527"),
    "baie": ("#8E2B3F", "#8E2B3F"),
    "tronc": ("#5E4632", "#5E4632"),
    "feuille": ("#3F6B2E", "#3F6B2E"),
    "feuille2": ("#557A3C", "#557A3C"),
    "pont": ("#8C6B4A", "#8C6B4A"),
    "coque": ("#5E4632", "#5E4632"),
    "coque2": ("#3A2A1E", "#3A2A1E"),
    "laiton": ("#C48D3F", "#C48D3F"),
    "toile": ("#EDE3CC", "#D6C6A2"),
    "toile2": ("#D6C6A2", "#A8936B"),
    "elio": ("#9DF0E6", "#3CC8BE"),
    "chanvre": ("#9C7A45", "#9C7A45"),
    "sable": ("#D9C58F", "#C9B37A"),
}
LUMINEUX = {"elio"}

class Monde:
    def __init__(s):
        s.b = {}
    def pose(s, x, y, z, m):
        s.b[(x, y, z)] = m
    def ote(s, x, y, z):
        s.b.pop((x, y, z), None)
    def a(s, x, y, z):
        return (x, y, z) in s.b

def rendu(monde, taille, graine=1, marge=40, halo=True):
    rnd = random.Random(graine)
    xs = [k[0] for k in monde.b]; ys = [k[1] for k in monde.b]; zs = [k[2] for k in monde.b]
    def proj(x, y, z):
        return ((x - y) * taille * COS, (x + y) * taille * 0.5 - z * taille)
    pts = [proj(x, y, z) for (x, y, z) in monde.b] + [proj(x + 1, y + 1, z) for (x, y, z) in monde.b] + [proj(x, y, z + 1) for (x, y, z) in monde.b]
    minx = min(p[0] for p in pts) - taille * 2 - marge; maxx = max(p[0] for p in pts) + taille * 2 + marge
    miny = min(p[1] for p in pts) - taille * 2 - marge; maxy = max(p[1] for p in pts) + taille + marge
    W, H = int(maxx - minx), int(maxy - miny)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lueur = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img); dl = ImageDraw.Draw(lueur)
    P = lambda x, y, z: (proj(x, y, z)[0] - minx, proj(x, y, z)[1] - miny)
    ordre = sorted(monde.b.items(), key=lambda kv: (kv[0][0] + kv[0][1] + kv[0][2], kv[0][2]))
    N = 4  # pixels par face, façon texture 16 px vue de loin
    def face(coins, couleur, m, sombre=1.0):
        # coins : o, u, v -> o + i*u + j*v ; découpée en N x N carreaux légèrement variés
        o, u, v = coins
        for i in range(N):
            for j in range(N):
                k = (0.9 + rnd.random() * 0.2) * sombre
                c = tuple(min(255, int(ch * k)) for ch in couleur)
                a = (o[0] + u[0] * i / N + v[0] * j / N, o[1] + u[1] * i / N + v[1] * j / N)
                b = (a[0] + u[0] / N, a[1] + u[1] / N)
                cc = (b[0] + v[0] / N, b[1] + v[1] / N)
                dd = (a[0] + v[0] / N, a[1] + v[1] / N)
                d.polygon([a, b, cc, dd], fill=c + (255,))
    for (x, y, z), m in ordre:
        dessus_c, cote_c = MATIERES[m]
        t_d = teintes(dessus_c); t_c = teintes(cote_c)
        # profondeur sous l'île : plus sombre vers le bas
        sombre = 1.0 if z >= -1 else max(0.55, 1 + z * 0.045)
        if not monde.a(x, y, z + 1):
            o = P(x, y, z + 1); u = vec(P(x + 1, y, z + 1), o); v = vec(P(x, y + 1, z + 1), o)
            face((o, u, v), t_d[0], m, sombre)
        if not monde.a(x + 1, y, z):
            o = P(x + 1, y, z + 1); u = vec(P(x + 1, y + 1, z + 1), o); v = vec(P(x + 1, y, z), o)
            face((o, u, v), t_c[1] if m != "herbe" else t_c[1], m, sombre)
            if m == "herbe":  # liseré d'herbe sur le côté
                d.polygon([o, add(o, u), add(add(o, u), mul(v, 0.22)), add(o, mul(v, 0.22))], fill=teintes("#5E9A3C")[1] + (255,))
        if not monde.a(x, y + 1, z):
            o = P(x, y + 1, z + 1); u = vec(P(x + 1, y + 1, z + 1), o); v = vec(P(x, y + 1, z), o)
            face((o, u, v), t_c[2], m, sombre)
            if m == "herbe":
                d.polygon([o, add(o, u), add(add(o, u), mul(v, 0.22)), add(o, mul(v, 0.22))], fill=teintes("#5E9A3C")[2] + (255,))
        if m in LUMINEUX and halo:
            cx, cy = P(x + 0.5, y + 0.5, z + 0.5)
            r = taille * 2.2
            dl.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 200, 190, 110))
    if halo:
        lueur = lueur.filter(ImageFilter.GaussianBlur(taille * 1.2))
        img = Image.alpha_composite(lueur, img)
    return img

def vec(a, o): return (a[0] - o[0], a[1] - o[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mul(a, k): return (a[0] * k, a[1] * k)

def ile(monde, cx, cy, rayon, profondeur, rnd, herbe="herbe"):
    """Disque d'herbe bosselé, terre puis cône de pierre qui pend en stalactites."""
    surface = []
    for x in range(cx - rayon - 2, cx + rayon + 3):
        for y in range(cy - rayon - 2, cy + rayon + 3):
            d = math.hypot(x - cx, (y - cy) * 1.1)
            bruit = math.sin(x * 1.7 + y * 0.6) * 0.9 + math.cos(y * 1.3 - x * 0.4) * 0.8
            if d <= rayon + bruit * 0.6:
                surface.append((x, y, d))
    for x, y, d in surface:
        monde.pose(x, y, 0, herbe)
        monde.pose(x, y, -1, "terre")
        if d < rayon - 0.5: monde.pose(x, y, -2, "terre")
        bas = int((1 - d / (rayon + 1)) * profondeur + rnd.random() * 2.2)
        for z in range(-3, -3 - bas, -1):
            monde.pose(x, y, z, "pierre" if rnd.random() > 0.25 else "pierre2")
        if bas > 3 and rnd.random() < 0.06:
            monde.pose(x, y, -3 - bas, "elio")
    return surface

def arbre(monde, x, y, h, rnd):
    for z in range(1, h + 1):
        monde.pose(x, y, z, "tronc")
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            for dz in range(h - 1, h + 2):
                if abs(dx) + abs(dy) + max(0, dz - h) * 2 <= 3 and not (dx == 0 and dy == 0 and dz < h):
                    if rnd.random() > 0.12:
                        monde.pose(x + dx, y + dy, dz, "feuille" if rnd.random() > 0.3 else "feuille2")
    monde.pose(x, y, h + 2, "feuille2")

def epave(monde, ox, oy):
    """L'Élio : coque échouée en biais, pont, mât brisé, voile déchirée, figure de laiton."""
    L = 15
    for i in range(L):
        larg = 1 if i == 0 else 3 if i in (1, 2, L - 1) else 5
        enfonce = 1 if i < 4 else 0
        for j in range(-larg // 2, larg - larg // 2):
            x, y = ox + i, oy + j
            # quille et flancs
            monde.pose(x, y, 1 - enfonce, "coque2" if abs(j) >= larg // 2 else "coque")
            if abs(j) >= larg // 2 or i in (0, L - 1):
                monde.pose(x, y, 2 - enfonce, "coque")
                if i > 2 and i % 3 != 1:
                    monde.pose(x, y, 3 - enfonce, "coque2")
            else:
                monde.pose(x, y, 2 - enfonce, "pont")
        # trou dans le pont (l'éclat du crash)
    for x, y in ((ox + 6, oy), (ox + 7, oy), (ox + 7, oy + 1)):
        monde.ote(x, y, 2); monde.ote(x, y, 3)
    # poupe surélevée
    for i in range(L - 3, L):
        for j in (-1, 0, 1):
            monde.pose(ox + i, oy + j, 3, "pont")
    monde.pose(ox + L - 1, oy, 4, "laiton")  # lanterne de poupe
    monde.pose(ox + L - 2, oy - 1, 4, "coque2")
    # proue : figure de laiton et éclat d'élio
    monde.pose(ox - 1, oy, 2, "laiton"); monde.pose(ox - 2, oy, 3, "laiton"); monde.pose(ox - 2, oy, 4, "elio")
    # mât brisé et vergue
    mx, my = ox + 9, oy
    for z in range(2, 14):
        monde.pose(mx, my, z, "tronc")
    monde.pose(mx, my, 14, "laiton")
    for dy in range(-4, 5):
        monde.pose(mx, my + dy, 12, "chanvre")
    # voile rapiécée qui pend, déchirée (face au joueur)
    trous = {(3, 5), (4, 5), (4, 6), (-4, 5), (2, 6), (4, 7), (-1, 8)}
    for dy in range(-4, 5):
        for z in range(5, 12):
            if (dy, z) in trous:
                continue
            monde.pose(mx + 1, my + dy, z, "toile" if (dy * 3 + z) % 5 else "toile2")
    # mât de misaine, cassé net, et son foc
    for z in range(2, 8):
        monde.pose(ox + 4, oy, z, "tronc")
    for dy in range(0, 4):
        for z in range(3, 7 - dy):
            monde.pose(ox + 3, oy + dy, z, "toile2" if dy % 2 else "toile")
    # second mât, tombé en travers sur l'île
    for i in range(7):
        monde.pose(ox + 3 - i, oy + 3 + i // 2, 1, "tronc")
    # caisses de survie et éclats d'élio échoués
    monde.pose(ox + 2, oy - 3, 1, "pont"); monde.pose(ox + 2, oy - 3, 2, "chanvre")
    monde.pose(ox + 3, oy - 3, 1, "pont")
    monde.pose(ox + 10, oy + 3, 1, "elio")

def principale():
    rnd = random.Random(7)
    m = Monde()
    surf = ile(m, 0, 0, 12, 14, rnd)
    # plage de sable côté proue
    for x, y, d in surf:
        if x < -7 and d > 7: m.pose(x, y, 0, "sable")
    epave(m, -8, -2)
    arbre(m, 6, -8, 5, rnd)
    arbre(m, -5, 8, 4, rnd)
    # ronces en bordure, avec baies
    for x, y, d in surf:
        if d > 9 and rnd.random() < 0.22 and not m.a(x, y, 1):
            m.pose(x, y, 1, "baie" if rnd.random() < 0.25 else "ronce")
    # cristal d'élio planté (le « phare » du camp)
    for z in range(1, 4):
        m.pose(7, 5, z, "elio")
    m.pose(8, 5, 1, "elio"); m.pose(7, 6, 1, "elio"); m.pose(7, 5, 4, "elio")
    # grande stalactite centrale qui porte un éclat
    for z in range(-17, -14):
        m.pose(0, 0, z, "pierre2")
    m.pose(0, 0, -18, "elio")
    return m

def ilot(graine, rayon, prof, avec_arbre=False, cristal=False):
    rnd = random.Random(graine)
    m = Monde()
    ile(m, 0, 0, rayon, prof, rnd)
    if avec_arbre: arbre(m, 0, 0, 4, rnd)
    if cristal:
        m.pose(0, 0, 1, "elio"); m.pose(0, 0, 2, "elio")
    return m

def ecrire(img, nom, largeurs):
    for w in largeurs:
        h = int(img.height * w / img.width)
        im = img.resize((w, h), Image.LANCZOS)
        im.save(os.path.join(SORTIE, f"{nom}-{w}.webp"), "WEBP", quality=86, method=6)
    print(nom, img.size)

if __name__ == "__main__":
    grande = rendu(principale(), 36, graine=3)
    ecrire(grande, "ile", [1280, 860, 560])
    grande.save(os.path.join(SORTIE, "ile.png"))
    ecrire(rendu(ilot(11, 4, 6, avec_arbre=True), 22, graine=5), "ilot-a", [420, 260])
    ecrire(rendu(ilot(23, 3, 5, cristal=True), 22, graine=6), "ilot-b", [340, 220])
    ecrire(rendu(ilot(31, 2, 4), 22, graine=8, halo=False), "ilot-c", [240, 160])
