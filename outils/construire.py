"""Construit les pages du site à partir de sources/pages/*.html et de donnees/site.json.

Usage : python outils/construire.py
- Chaque source commence par un commentaire JSON : titre, description, chemin, nav, scripts, image.
- {{cle}} est remplacé par la valeur de site.json (ex. {{adresse_jeu}}, {{liens.discord}}).
- Écrit aussi sitemap.xml et robots.txt. Aucun module à installer (Python 3 seul).
"""
import json, os, re, html, datetime

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = json.load(open(os.path.join(RACINE, "donnees", "site.json"), encoding="utf-8"))
GABARIT = open(os.path.join(RACINE, "sources", "gabarit.html"), encoding="utf-8").read()

def valeur(cle):
    v = SITE
    for morceau in cle.split("."):
        v = v.get(morceau, "") if isinstance(v, dict) else ""
    return v if isinstance(v, (str, int, float)) else ""

def catalogue():
    """Rend le catalogue de la boutique en HTML (évite que la page saute au chargement)."""
    d = json.load(open(os.path.join(RACINE, "donnees", "boutique.json"), encoding="utf-8"))
    e = lambda t: html.escape(str(t), quote=True)
    prix = lambda p: (f"{p:,.2f}".replace(",", " ").replace(".", ",")) + " €"
    onglets = "".join(f'<a href="#cat-{e(c["id"])}">{e(c["nom"])}</a>' for c in d["categories"])
    blocs = []
    for c in d["categories"]:
        arts = [a for a in d["articles"] if a["categorie"] == c["id"]]
        if not arts: continue
        cartes = []
        for a in arts:
            if a.get("prix_elios") is not None:
                pied = f'<span class="prix elios"><img src="/assets/img/icones/elio.svg" alt="" width="20" height="20">{a["prix_elios"]}<small> Élios, en jeu</small></span>'
            else:
                bouton = (f'<button class="bouton petit" type="button" data-acheter="{e(a["id"])}">{"Faire un don" if a.get("prix_libre") else "Acheter"}<span class="sr"> : {e(a["nom"])}</span></button>'
                          if d["mode"] != "apercu" else '<span class="pastille">Bientôt</span>')
                pied = (f'<span class="prix">{"dès " if a.get("prix_libre") else ""}{prix(a["prix"])}{"<small> à vie</small>" if a.get("a_vie") else ""}</span>'
                        + bouton)
            cartes.append(f'<article class="cadre article"><img src="/assets/img/icones/{e(a["icone"])}.svg" alt="" width="56" height="56" class="icone"><h3>{e(a["nom"])}</h3><p>{e(a["texte"])}</p><div class="pied-article">{pied}</div></article>')
        blocs.append(f'<section class="categorie" id="cat-{e(c["id"])}" aria-labelledby="t-{e(c["id"])}"><h2 id="t-{e(c["id"])}">{e(c["nom"])}</h2><p class="discret">{e(c["description"])}</p><div class="grille articles">{"".join(cartes)}</div></section>')
    return onglets, "".join(blocs)

def remplir(texte):
    return re.sub(r"\{\{\s*([\w.-]+)\s*\}\}", lambda m: html.escape(str(valeur(m.group(1))), quote=True), texte)

NAV = [("serveur", "Le serveur", "/serveur/"), ("voter", "Voter", "/voter/"), ("boutique", "Boutique", "/boutique/"), ("reglement", "Règlement", "/reglement/")]

def nav(actif):
    liens = []
    for cle, nom, url in NAV:
        cur = ' aria-current="page"' if cle == actif else ""
        liens.append(f'<a href="{url}"{cur}>{nom}</a>')
    if SITE["liens"].get("discord"):
        liens.append(f'<a href="{html.escape(SITE["liens"]["discord"])}" rel="noopener">Discord</a>')
    return "\n        ".join(liens)

pages = []
dossier = os.path.join(RACINE, "sources", "pages")
for nom in sorted(os.listdir(dossier)):
    if not nom.endswith(".html"):
        continue
    brut = open(os.path.join(dossier, nom), encoding="utf-8").read()
    m = re.match(r"\s*<!--(\{.*?\})-->\s*", brut, re.S)
    meta = json.loads(m.group(1)); corps = brut[m.end():]
    chemin = meta["chemin"]  # "" pour l'accueil, "voter/" etc., "404.html" pour la page d'erreur
    sortie = os.path.join(RACINE, chemin if chemin.endswith(".html") else os.path.join(chemin, "index.html"))
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    url = SITE["domaine"].rstrip("/") + "/" + ("" if chemin.endswith(".html") else chemin)
    titre = meta["titre"] if meta.get("titre_seul") else f'{meta["titre"]} · {SITE["nom_long"]}'
    scripts = "".join(f'\n  <script src="/assets/js/{s}" defer></script>' for s in meta.get("scripts", []))
    page = GABARIT
    for cle, val in {
        "TITRE": html.escape(titre), "DESCRIPTION": html.escape(meta["description"], quote=True),
        "URL": url, "IMAGE": SITE["domaine"].rstrip("/") + "/" + meta.get("image", "assets/img/partage.png"),
        "NAV": nav(meta.get("nav", "")), "SCRIPTS": scripts, "CLASSE": meta.get("classe", ""),
        "ROBOTS": "noindex" if meta.get("noindex") else "index,follow", "CORPS": corps,
        "PRECHARGE": meta.get("precharge", ""),
    }.items():
        page = page.replace("%%" + cle + "%%", val)
    if "%%CATALOGUE%%" in page:
        ong, cat = catalogue()
        page = page.replace("%%ONGLETS%%", ong).replace("%%CATALOGUE%%", cat)
    open(sortie, "w", encoding="utf-8").write(remplir(page))
    if not meta.get("noindex"):
        pages.append((url, meta.get("priorite", "0.6")))
    print("écrit", os.path.relpath(sortie, RACINE))

jour = datetime.date.today().isoformat()
with open(os.path.join(RACINE, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for url, prio in pages:
        f.write(f"  <url><loc>{url}</loc><lastmod>{jour}</lastmod><priority>{prio}</priority></url>\n")
    f.write("</urlset>\n")
with open(os.path.join(RACINE, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\nDisallow: /docs/\nDisallow: /outils/\nDisallow: /sources/\nSitemap: {SITE['domaine'].rstrip('/')}/sitemap.xml\n")
print("sitemap.xml et robots.txt écrits")
