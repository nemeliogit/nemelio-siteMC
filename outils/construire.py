"""Construit le site à partir de sources/ et de donnees/ (Python 3 seul, rien à installer).

Usage : python outils/construire.py
- Feuille de style : sources/css/*.css, concaténées dans l'ordre des noms -> assets/css/site.css.
  00-jetons.css porte toute la marque (couleurs, polices, rythmes) : c'est le seul fichier à changer
  pour habiller une autre activité avec le même gabarit (voir docs/GABARIT.md).
- Pages : chaque sources/pages/*.html commence par un commentaire JSON (titre, description, chemin,
  nav, scripts, modules, image, classe, precharge, noindex, priorite) et passe dans sources/gabarit.html.
- {{cle}} est remplacé par la valeur de donnees/site.json (ex. {{adresse_jeu}}) ; {{caisses.x.y}} et
  {{monde.x}} lisent donnees/caisses.json et donnees/monde.json.
- %%CHIFFRES%%, %%SEMAINE%%, %%BESTIAIRE%%, %%COMPAGNONS%%, %%NAUFRAGES%%, %%CAMPS%% : blocs de l'accueil rendus depuis donnees/monde.json (lui-même tiré des configs
  du serveur par outils/monde_depuis_configs.py). Le contenu est donc dans la page, lisible sans script.
- <!--si:beta-->…<!--sinon-->…<!--fin--> : garde le premier texte tant que `statut` vaut « beta-fermee » dans site.json,
  le second ensuite. <!--si:adresse--> suit `adresse_active` (l'adresse de jeu ne se propose que si elle répond),
  <!--si:apercu--> suit le mode de la boutique (rien à vendre : ni articles ni prix). Pas d'imbrication.
- Écrit aussi sitemap.xml, robots.txt et llms.txt (résumé pour les assistants IA), et pose dans chaque page
  indexée ses données structurées schema.org (JSON-LD : site, serveur, FAQ, fil d'Ariane).
"""
import json, unicodedata, os, re, html, datetime, glob

RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
def lire(*p): return open(os.path.join(RACINE, *p), encoding="utf-8").read()
def lire_json(*p): return json.loads(lire(*p))

SITE = lire_json("donnees", "site.json")
MONDE = lire_json("donnees", "monde.json")
CAISSES = lire_json("donnees", "caisses.json")
# mobs du config.yml qui ne se montrent pas (mob du jeu de base, formes d'un même monstre) : "hors_vitrine" dans monde-textes.json
MONDE["mobs"] = {k: m for k, m in MONDE["mobs"].items() if not m.get("hors_vitrine")}
CONDITIONS = {"beta": SITE["statut"] == "beta-fermee", "adresse": bool(SITE.get("adresse_active")),
              "apercu": lire_json("donnees", "boutique.json")["mode"] == "apercu"}
GABARIT = lire("sources", "gabarit.html")
e = lambda t: html.escape(str(t), quote=True)


# ------------------------------------------------------------------ feuille de style
def feuille():
    morceaux = []
    for f in sorted(glob.glob(os.path.join(RACINE, "sources", "css", "*.css"))):
        t = open(f, encoding="utf-8").read()
        t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)              # commentaires
        t = re.sub(r"\n\s*\n+", "\n", t)                          # lignes vides
        t = "\n".join(l.strip() for l in t.splitlines() if l.strip())
        morceaux.append(f"/* {os.path.basename(f)} */\n" + t)
    entete = "/* Généré par outils/construire.py depuis sources/css/ : ne pas modifier ici. */\n"
    open(os.path.join(RACINE, "assets", "css", "site.css"), "w", encoding="utf-8").write(entete + "\n".join(morceaux) + "\n")
    print("écrit assets/css/site.css")


# ------------------------------------------------------------------ valeurs
def valeur(cle):
    racines = {"caisses": CAISSES, "monde": MONDE}
    tete, _, reste = cle.partition(".")
    v, chemin = (racines[tete], reste) if tete in racines and reste else (SITE, cle)
    for morceau in chemin.split("."):
        v = v.get(morceau, "") if isinstance(v, dict) else ""
    return v if isinstance(v, (str, int, float)) else ""

def lien_discord(page):
    """Le lien Discord de donnees/site.json écrit dans le HTML lui-même (lisible sans JavaScript et par les moteurs) :
    pied de page (« Discord : bientôt » devient le lien) et éléments [data-si-discord] (bouton de l'accueil, mention du bandeau bêta).
    Sans lien, rien ne change : commun.js garde « bientôt » et cache ces éléments."""
    url = SITE.get("liens", {}).get("discord")
    if not url: return page
    page = page.replace('<li><span class="discret">Discord : bientôt</span></li>',
                        f'<li><a href="{e(url)}" target="_blank" rel="noopener">Discord</a></li>')
    page = re.sub(r'<a ([^>]*?)href="#" data-si-discord hidden', lambda m: f'<a {m.group(1)}href="{e(url)}" data-si-discord', page)
    page = page.replace("data-si-discord hidden", "data-si-discord")
    insta = SITE.get("liens", {}).get("instagram")
    if insta:  # pied de page, juste après le Discord ; vide dans site.json = rien d'affiché
        page = page.replace(f'<li><a href="{e(url)}" target="_blank" rel="noopener">Discord</a></li>',
                            f'<li><a href="{e(url)}" target="_blank" rel="noopener">Discord</a></li>'
                            f'<li><a href="{e(insta)}" target="_blank" rel="noopener">Instagram</a></li>', 1)
    return page


def choisir(texte):
    """Garde la bonne moitié des blocs <!--si:condition-->oui<!--sinon-->non<!--fin--> (condition : voir CONDITIONS)."""
    def garder(m):
        oui, _, non = m.group(2).partition("<!--sinon-->")
        return oui if CONDITIONS[m.group(1)] else non
    return re.sub(r"<!--si:(\w+)-->(.*?)<!--fin-->", garder, texte, flags=re.S)

def remplir(texte):
    return re.sub(r"\{\{\s*([\w.-]+)\s*\}\}", lambda m: e(valeur(m.group(1))), texte)


# ------------------------------------------------------------------ blocs de l'accueil
JOURS = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
JOURS_LONGS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
def court(nom): return re.sub(r"^(Les|La|Le|L')\s*", "", nom)
def nombre(n): return f"{n:,}".replace(",", " ")

def chiffres():
    items = [(len(MONDE["mobs"]), "monstres dessinés pour le serveur"),
             (len(MONDE["metiers"]), "métiers, chacun son maître"),
             (4, "îles de départ au choix"),
             (len(ailes_actives()), "mondes sous les îles")]
    return "".join(f'<div data-revele style="--i:{i}"><dt>{e(t)}</dt><dd data-compte="{n}">{n}</dd></div>' for i, (n, t) in enumerate(items))

def ailes_actives(): return [a for a in MONDE["ailes"] if a["jours"]]

def semaine():
    par_jour = {}
    for a in ailes_actives():
        for j in a["jours"]: par_jour[j] = a
    li = []
    for j in range(7):
        a = par_jour.get(j)
        if a:
            li.append(f'<li data-jour="{j}" data-aile="{e(a["id"])}" data-nom="{e(a["nom"])}" data-accroche="{e(a.get("accroche", ""))}" style="--teinte:{e(a["couleur"])}"><span class="j" aria-hidden="true">{JOURS[j]}</span>'
                      f'<span class="sr">{JOURS_LONGS[j]} : </span><span class="a">{e(court(a["nom"]))}</span></li>')
        else:
            li.append(f'<li data-jour="{j}"><span class="j" aria-hidden="true">{JOURS[j]}</span><span class="sr">{JOURS_LONGS[j]} : </span><span class="a">Repos</span></li>')
    legende = "".join(f'<li style="--teinte:{e(a["couleur"])}">{e(a["nom"])}</li>' for a in ailes_actives())
    return "".join(li) + f'</ol><ul class="legende-semaine" aria-hidden="true">{legende}</ul><ol hidden>'

def bouton_mob(ident, niveau, premier):
    m = MONDE["mobs"][ident]
    return (f'<button class="mob" type="button" aria-pressed="{"true" if premier else "false"}" data-mob="{e(ident)}" data-nom="{e(m["nom"])}" data-pv="{m["pv"]}" '
            f'data-truc="{e(m.get("truc", ""))}" data-niveau="{e(niveau)}">{e(m["nom"])}</button>')

def bestiaire():
    actives = ailes_actives()
    out = ['<div class="choix" role="group" aria-label="Monde des Profondeurs">']
    for i, a in enumerate(actives):
        out.append(f'<button class="puce" type="button" aria-pressed="{"true" if i == 0 else "false"}" data-aile-choix="{e(a["id"])}" style="--teinte:{e(a["couleur"])}">{e(a["nom"])}</button>')
    out.append("</div>")
    # une aile sans jour de rotation se creuse encore : une seule ligne discrète, ni nom, ni image (correction 1, §2.1)
    for a in MONDE["ailes"]:
        if not a["jours"] and a.get("accroche"):
            out.append(f'<p class="petit discret aile-creuse">{e(a["accroche"])}</p>'); break
    premier = None
    for i, a in enumerate(actives):
        vus = set(); lignes = []
        for niv in a["niveaux"]:
            neufs = [m for m in niv["mobs"] if m not in vus and m in MONDE["mobs"]]
            vus.update(niv["mobs"])
            if not neufs: continue
            boutons = ""
            for mm in neufs:
                boutons += bouton_mob(mm, f'dès le niveau {niv["niveau"]}', premier is None)
                premier = premier or mm
            lignes.append((niv["niveau"], f'<div class="niveau"><span class="n">Niv. {niv["niveau"]}</span><div class="mobs">{boutons}</div></div>'))
        fond = max((n["niveau"] for n in a["niveaux"]), default=5)
        # le gardien se place après le niveau où il garde l'escalier (gardien-niveaux du bestiaire), le boss tout au fond
        ng = (a.get("gardien_niveaux") or [None])[0]
        for cle, titre, classe, rang, ou in (("gardien", "Gardien", "gardien", (ng or fond) + .5, f"gardien du niveau {ng}" if ng else "gardien"),
                                             ("boss", "Boss", "boss", fond + 1, f"au fond du niveau {fond}")):
            if a.get(cle) and a[cle] in MONDE["mobs"]:
                lignes.append((rang, f'<div class="niveau {classe}"><span class="n">{titre}</span><div class="mobs">{bouton_mob(a[cle], ou, False)}</div></div>'))
        lignes = [l for _, l in sorted(lignes, key=lambda x: x[0])]
        out.append(f'<div class="niveaux" data-aile="{e(a["id"])}" style="--teinte:{e(a["couleur"])}"{"" if i == 0 else " hidden"}>{"".join(lignes)}</div>')
    m = MONDE["mobs"][premier]
    out.append(f'<div class="fiche-mob" data-fiche-mob aria-live="polite"><p class="nom-mob" data-f-nom>{e(m["nom"])}</p>'
               f'<p class="pv"><span class="coeur" aria-hidden="true"></span><span data-f-pv>{m["pv"]}</span> PV · <span data-f-niveau>dès le niveau 1</span></p>'
               f'<p class="truc" data-f-truc>{e(m.get("truc", ""))}</p></div>')
    return "".join(out)

def compagnons():
    cs = MONDE["compagnons"]
    out = ['<div class="choix" role="group" aria-label="Compagnon" data-revele>']
    for i, c in enumerate(cs):
        out.append(f'<button class="puce{" a-venir" if c.get("a_venir") else ""}" type="button" aria-pressed="{"true" if i == 0 else "false"}" data-compagnon="{e(c["id"])}" data-modele="{e(c["modele"])}" style="--teinte:{e(c["couleur"])}">'
                   f'{e(c["nom"])}{"<small>arrive avec la Bibliothèque</small>" if c.get("a_venir") else ""}</button>')
    out.append("</div>")
    rs = MONDE["raretes"]
    # une ligne et six points de couleur, sans chiffres (correction 1, §2.3) ; les seuils sont dans la FAQ du serveur
    points = "".join(f'<li style="--r:{e(r["couleur"])}" title="{e(r["nom"])}"><span class="sr">{e(r["nom"])}</span></li>' for r in rs)
    for i, c in enumerate(cs):
        t = c.get("talent", {})
        chances = t.get("chances")
        if chances:
            echelle = (f'<p class="legende-raretes">Fusionne tes captures : de {e(rs[0]["nom"])} à {e(rs[-1]["nom"])}, son talent se renforce '
                       f'(de {min(chances)} à {max(chances)}&nbsp;% de chances).</p><ol class="points-raretes" aria-label="Les {len(rs)} raretés">{points}</ol>')
        else:
            echelle = ""
        out.append(f'<div class="fiche-compagnon" data-fiche="{e(c["id"])}" style="--teinte:{e(c["couleur"])}"{"" if i == 0 else " hidden"}>'
                   f'<p class="ou">{"Arrive avec" if c.get("a_venir") else "Vit dans"} <b>{e(c.get("ou", ""))}</b></p>'
                   f'<p class="accroche-compagnon">{e(c.get("accroche", ""))}</p>'
                   f'<h3>Talent : {e(t.get("nom", ""))}</h3><p class="talent">{e(t.get("description", ""))}</p>{echelle}</div>')
    out.append(f'<p class="petit discret regles-capture">Au filet, {MONDE["captures_par_jour"]} captures par jour · ils t\'attendent à la ménagerie, <b>/menagerie</b></p>')
    return "".join(out)

def naufrages():
    out = []
    for i, n in enumerate(MONDE["naufrages"]):
        out.append(f'<button class="puce" type="button" aria-pressed="{"true" if i == 0 else "false"}" data-naufrage="{i}" data-modele="{e(n["modele"])}" '
                   f'data-bulles="{e(json.dumps(n.get("bulles", []), ensure_ascii=False))}" style="--teinte:{e(n.get("couleur", "#C48D3F"))}">{e(n["nom"])}<small>{e(n.get("role", ""))}</small></button>')
    return "".join(out)

def camps():
    metiers = {m["id"]: m for m in MONDE["metiers"]}
    out = []
    for i, c in enumerate(MONDE["camps"]):
        lis = "".join(f'<li><b>{e(metiers[m]["nom"])}</b><span>{e(metiers[m].get("geste", ""))}</span><small>Maître : {e(metiers[m]["maitre"])}</small></li>'
                      for m in c["metiers"] if m in metiers)
        out.append(f'<article class="camp-bloc" style="--teinte:{e(c["couleur"])}" data-revele="{"gauche" if i == 0 else "droite"}">'
                   f'<p class="devise-camp">{e(c.get("devise", ""))}</p><h3>{e(c["nom"])}</h3>{f'<p class="chef-camp">{e(c["chef"])}</p>' if c.get("chef") else ""}<p class="lignes">{e(" ".join(c.get("lignes", [])))}</p><ul class="metiers">{lis}</ul></article>')
    return "".join(out)

def raretes():
    """Seuils de rareté des compagnons, en une phrase (FAQ de la page Le serveur)."""
    rs = MONDE["raretes"]
    return _et([f'{e(r["nom"])} ({nombre(r["captures"])})' for r in rs])

def equipage():
    """Registre de bord de l'Élio (page Le serveur), depuis les naufragés de monde.json."""
    lignes = "".join(f'<tr style="--i:{i}"><td class="no">{i + 1:02d}</td><th scope="row">{e(n["nom"])}</th><td>{e(n.get("role", ""))}</td></tr>'
                     for i, n in enumerate(n for n in MONDE["naufrages"] if not n["modele"].startswith("farfadet")))
    return ('<table class="registre-table"><caption class="sr">Équipage de l\'Élio</caption><thead><tr><th scope="col">N°</th>'
            f'<th scope="col">Nom</th><th scope="col">À bord</th></tr></thead><tbody>{lignes}</tbody></table>')

# ------------------------------------------------------------------ vote (depuis caisses.json, généré par le dépôt du serveur)
NOMS_CLES = {c["id"]: c["cle"] for c in CAISSES["caisses"]}
def _pieces(cmds): return sum(int(m) for c in cmds or [] for m in re.findall(r"pieces donner \{joueur\} (\d+)", c))
def _cles_cmd(cmds): return [(k, int(n)) for c in cmds or [] for k, n in re.findall(r"crate cle \{joueur\} (\w+) (\d+)", c)]
def _cles(liste):
    morceaux = []
    for k, n in liste:
        nom = NOMS_CLES.get(k, k)
        nom = nom[0].lower() + nom[1:]
        morceaux.append(f"{n} {nom}" if n == 1 else f"{n} {nom.replace('Clé', 'clés').replace('clé', 'clés')}")
    return morceaux
def _et(liste): return " et ".join(", ".join(liste[:-1]) and [", ".join(liste[:-1]), liste[-1]] or liste)

def piste_votes():
    """Piste des récompenses : chaque vote, les paliers personnels, la vote party de la communauté."""
    d = CAISSES; etapes = []
    pv = _cles(list(d["par_vote"].get("cles", {}).items())) + ([f'{_pieces(d["par_vote"].get("commandes"))} pièces'] if _pieces(d["par_vote"].get("commandes")) else [])
    etapes.append(("1", "À chaque vote", _et(pv), f'Une fois toutes les {nombre(d["delai_heures"])} h par site.', ""))
    for p in d.get("paliers", []):
        etapes.append((str(p["tous"]), f'Tous les {p["tous"]} votes', "En plus : " + _et(_cles(list(p.get("cles", {}).items()))), "Compté sur tes votes à toi.", ""))
    vp = d.get("vote_party") or {}
    if vp.get("objectif"):
        r = ([f'{_pieces(vp.get("commandes"))} pièces'] if _pieces(vp.get("commandes")) else []) + _cles(_cles_cmd(vp.get("commandes")))
        etapes.append((str(vp["objectif"]), "Vote party", "Pour chaque joueur connecté : " + _et(r), f'Tous les {vp["objectif"]} votes de toute la communauté.', " commun"))
    lis = "".join(f'<li class="etape-vote{cl}" style="--i:{i}"><span class="jalon"><b>{e(n)}</b></span><h3>{e(t)}</h3><p>{e(g)}.</p><p class="discret">{e(x)}</p></li>'
                  for i, (n, t, g, x, cl) in enumerate(etapes))
    return f'<ol class="piste" style="--n:{len(etapes)}" data-revele>{lis}</ol>'


# icônes de caisse en pixel art (16 x 16), dessinées ici pour rester modifiables sans outil
PALETTE_PIXEL = {"#": "#1C1712", "o": "#A07A50", "O": "#6E5136", "i": "#9AA0A6", "I": "#5F656B", "b": "#7A5C3E", "B": "#4E3A28",
                 "g": "#F2CB7E", "G": "#C48D3F", "R": "#3A2A1E", "e": "#3CC8BE", "E": "#9DF0E6"}
ICONES_CAISSES = {
    "tonneau": ["................", ".....######.....", "....#oooooo#....", "...#oOOOOOOo#...", "...#iiiiiiii#...", "..#oOOOOOOOOo#..",
                "..#oOOOOOOOOo#..", "..#OOOOOOOOOO#..", "..#iiiiiiiiii#..", "..#oOOOOOOOOo#..", "..#oOOOOOOOOo#..", "...#oOOOOOOo#...",
                "...#IIIIIIII#...", "....#oOOOOo#....", ".....######.....", "................"],
    "malle":   ["................", "................", "..############..", ".#bbbbbbbbbbbb#.", ".#bBBBBBBBBBBb#.", ".#iiiiiiiiiiii#.",
                ".#bBBBBBBBBBBb#.", ".##############.", ".#bBBBBiiBBBBb#.", ".#bBBBBIIBBBBb#.", ".#iiiiiiiiiiii#.", ".#bBBBBBBBBBBb#.",
                ".#bBBBBBBBBBBb#.", ".##############.", "................", "................"],
    "capitaine": ["................", "................", "..############..", ".#gggggggggggg#.", ".#gRRRRRRRRRRg#.", ".#gRRRRRRRRRRg#.",
                  ".#GGGGGGGGGGGG#.", ".######EE######.", ".#gRRRReeRRRRg#.", ".#gRRRRRRRRRRg#.", ".#gRRRRRRRRRRg#.", ".#gRRRRRRRRRRg#.",
                  ".#GGGGGGGGGGGG#.", ".##############.", "................", "................"],
}
def pixel_svg(lignes, taille=56):
    rects = []
    for y, ligne in enumerate(lignes):
        x = 0
        while x < len(ligne):
            c = ligne[x]; n = 1
            while x + n < len(ligne) and ligne[x + n] == c: n += 1
            if c in PALETTE_PIXEL: rects.append(f'<rect x="{x}" y="{y}" width="{n}" height="1" fill="{PALETTE_PIXEL[c]}"/>')
            x += n
    return f'<svg viewBox="0 0 16 16" width="{taille}" height="{taille}" shape-rendering="crispEdges" aria-hidden="true" focusable="false">{"".join(rects)}</svg>'

def _caisse(c, ouvert):
    """Une caisse et ses lots, repliable : huit listes dépliées feraient une page interminable."""
    plus = max(l["chance"] for l in c["lots"]) or 1
    lots = "".join(f'<li class="lot{" rare" if l.get("annonce") else ""}"><span class="nom-lot">{e(l["nom"])}</span>'
                   f'<span class="chance"><i style="--part:{l["chance"] / plus:.3f}"></i>{e(str(l["chance"]).replace(".", ","))}&nbsp;%</span></li>' for l in c["lots"])
    icone = pixel_svg(ICONES_CAISSES[c["id"]], 40) if c["id"] in ICONES_CAISSES else '<img src="/assets/img/icones/caisse.svg" alt="" width="40" height="40">'
    return (f'<details class="caisse" style="--teinte:{e(c["couleur"])}"{" open" if ouvert else ""}><summary><span class="caisse-ico">{icone}</span>'
            f'<span class="caisse-nom"><b>{e(c["nom"])}</b><small>{e(c.get("lieu", ""))} · {len(c["lots"])} lots</small></span></summary>'
            f'<ul class="lots" aria-label="Lots et chances : {e(c["nom"])}">{lots}</ul></details>')

def caisses_vote():
    """Rangées par clé : une clé de vote ouvre deux caisses au choix (« cle-de » du config.yml), chaque camp a la sienne."""
    out = []
    for i, c in enumerate(c for c in CAISSES["caisses"] if not c.get("cle_de")):
        groupe = [c] + [j for j in CAISSES["caisses"] if j.get("cle_de") == c["id"]]
        choix = '<p class="petit discret">Une clé, une caisse : à toi de choisir laquelle.</p>' if len(groupe) > 1 else ""
        out.append(f'<article class="caisse-carte" style="--teinte:{e(c["couleur"])};--i:{i % 3}" data-revele>'
                   f'<h3>{e(c["cle"])}</h3><p class="obtenir">{e(c["obtenir"])}</p>'
                   f'<p class="cle-desc">{e(c.get("description_cle", ""))}</p>{choix}'
                   + "".join(_caisse(g, k == 0) for k, g in enumerate(groupe)) + "</article>")
    return "".join(out)

def nb_caisses(): n = len(CAISSES["caisses"]); return {3: "Trois", 5: "Cinq", 6: "Six", 7: "Sept", 8: "Huit", 9: "Neuf"}.get(n, str(n))
def nb_mondes(): return {3: "Trois", 4: "Quatre", 5: "Cinq", 6: "Six"}.get(len(ailes_actives()), str(len(ailes_actives())))
def mondes(): return e(_et([a["nom"][0].lower() + a["nom"][1:] for a in ailes_actives()]))

BLOCS = {"CHIFFRES": chiffres, "SEMAINE": semaine, "BESTIAIRE": bestiaire,
         "COMPAGNONS": compagnons, "NAUFRAGES": naufrages, "CAMPS": camps,
         "EQUIPAGE": equipage, "RARETES": raretes, "PISTE_VOTES": piste_votes, "CAISSES_VOTE": caisses_vote, "NB_CAISSES": nb_caisses, "NB_MONDES": nb_mondes, "MONDES": mondes}


# ------------------------------------------------------------------ boutique
def catalogue():
    """Rend le catalogue de la boutique en HTML (évite que la page saute au chargement)."""
    d = lire_json("donnees", "boutique.json")
    prix = lambda p: (f"{p:,.2f}".replace(",", " ").replace(".", ",")) + " €"
    onglets = "".join(f'<a href="#cat-{e(c["id"])}">{e(c["nom"])}</a>' for c in d["categories"])
    blocs = []
    for c in d["categories"]:
        arts = [a for a in d["articles"] if a["categorie"] == c["id"]]
        if not arts: continue
        cartes = []
        for k, a in enumerate(arts):
            if a.get("prix_elios") is not None:
                pied = f'<span class="prix elios"><img src="/assets/img/icones/elio.svg" alt="" width="20" height="20">{a["prix_elios"]}<small> Élios, en jeu</small></span>'
            else:
                bouton = (f'<button class="bouton petit" type="button" data-acheter="{e(a["id"])}">{"Faire un don" if a.get("prix_libre") else "Acheter"}<span class="sr"> : {e(a["nom"])}</span></button>'
                          if d["mode"] != "apercu" else '<span class="pastille">Bientôt</span>')
                pied = (f'<span class="prix">{"dès " if a.get("prix_libre") else ""}{prix(a["prix"])}{"<small> à vie</small>" if a.get("a_vie") else ""}</span>' + bouton)
            # Élios : un cristal de plus à chaque palier ; sinon l'icône de l'article
            n = min(4, k + 1) if c["id"] == "elios" else 1
            icones = "".join(f'<img src="/assets/img/icones/{e(a["icone"])}.svg" alt="" width="48" height="48" style="--j:{j}">' for j in range(n))
            cartes.append(f'<article class="carte article" data-revele style="--i:{k % 4}"><div class="article-ico n{n}">{icones}</div><h3>{e(a["nom"])}</h3><p>{e(a["texte"])}</p><div class="pied-article">{pied}</div></article>')
        blocs.append(f'<section class="categorie" id="cat-{e(c["id"])}" aria-labelledby="t-{e(c["id"])}"><div class="categorie-tete"><h2 id="t-{e(c["id"])}">{e(c["nom"])}</h2><p class="discret">{e(c["description"])}</p></div><div class="grille articles">{"".join(cartes)}</div></section>')
    textes = {"apercu": "<strong>Aperçu.</strong> La boutique ouvrira avec le serveur. Rien ne peut encore s'acheter, et rien n'a de prix pour l'instant.",
              "test": f"<strong>Mode test.</strong> Les paiements passent par le bac à sable de {e(d['prestataire']['nom'])} : aucune carte n'est débitée et rien n'est livré en jeu."}
    mode = f'<p class="encart attention etat-boutique" data-mode-boutique data-revele>{textes[d["mode"]]}</p>' if d["mode"] in textes else '<p class="encart" data-mode-boutique hidden></p>'
    return onglets, "".join(blocs), mode



def ancre(t):
    t = re.sub(r"<[^>]+>", "", t).lower()
    t = unicodedata.normalize("NFD", t)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def sommaire(corps):
    """Pages de texte : donne une ancre à chaque <h2> et remplace %%SOMMAIRE%% par la liste des sections."""
    if "%%SOMMAIRE%%" not in corps: return corps
    titres = []
    def poser(m):
        texte = m.group(1); a = ancre(texte); titres.append((a, re.sub(r"^\d+\.\s*", "", re.sub(r"<[^>]+>", "", texte))))
        return f'<h2 id="{a}">{texte}</h2>'
    corps = re.sub(r"<h2>(.*?)</h2>", poser, corps)
    liens = "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in titres)
    return corps.replace("%%SOMMAIRE%%", f'<p class="sommaire-titre">Sur cette page</p><ol>{liens}</ol>')

# ------------------------------------------------------------------ navigation
NAV = [("serveur", "Le serveur", "/serveur/"), ("journal", "Journal", "/journal/"), ("voter", "Voter", "/voter/"),
       ("boutique", "Boutique", "/boutique/"), ("reglement", "Règlement", "/reglement/")]
# en bêta fermée, personne ne peut encore voter : la page reste (pied de page, accueil), pas dans le menu
if CONDITIONS["beta"]: NAV = [n for n in NAV if n[0] != "voter"]
def nav(actif):
    liens = []
    for i, (cle, nom, url) in enumerate(NAV):
        cur = ' aria-current="page"' if cle == actif else ""
        liens.append(f'<a href="{url}"{cur} style="--i:{i}">{nom}</a>')
    if SITE["liens"].get("discord"):
        liens.append(f'<a href="{e(SITE["liens"]["discord"])}" target="_blank" rel="noopener" style="--i:{len(NAV)}">Discord</a>')
    return "\n          ".join(liens)


# ------------------------------------------------------------------ référencement (moteurs et IA)
STATUT_SCHEMA = {"ouvert": "https://schema.org/OnlineServerStatus",
                 "maintenance": "https://schema.org/OfflineTemporarilyServerStatus"}

def texte_brut(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()

def faq_de(page):
    """Questions de la FAQ telles qu'affichées (<details name="faq">), pour qu'elles ne divergent jamais."""
    return [(texte_brut(q), texte_brut(r)) for q, r in
            re.findall(r'<details name="faq"[^>]*><summary>(.*?)</summary><div>(.*?)</div></details>', page, re.S)]

def donnees_structurees(meta, url, titre, page):
    """Données structurées schema.org (JSON-LD) : qui publie, le site, le serveur, la FAQ, le fil d'Ariane.
    Tout vient de donnees/site.json et du texte de la page : rien d'inventé, ni note ni avis."""
    if meta.get("noindex"): return ""
    dom = SITE["domaine"].rstrip("/")
    org = {"@type": "Organization", "@id": dom + "/#nemelio", "name": SITE["nom"], "url": dom + "/",
           "logo": dom + "/assets/img/embleme-512.png", "email": SITE["contact"]}
    ailleurs = [v for v in SITE.get("liens", {}).values() if isinstance(v, str) and v.startswith("https://")]
    if ailleurs: org["sameAs"] = ailleurs
    graphe = [org,
              {"@type": "WebSite", "@id": dom + "/#site", "name": SITE["nom_long"],
               # noms de repli pour Google, par ordre de préférence ; le domaine en dernier, comme il le recommande
               "alternateName": [SITE["nom"], f'{SITE["nom"]} MC', dom.split("//")[-1]],
               "url": dom + "/", "inLanguage": "fr-FR", "publisher": {"@id": org["@id"]}}]
    page_web = {"@type": "WebPage", "@id": url, "url": url, "name": titre, "description": meta["description"],
                "inLanguage": "fr-FR", "isPartOf": {"@id": dom + "/#site"}, "primaryImageOfPage": {"@type": "ImageObject", "url": dom + "/" + meta.get("image", SITE["image_partage"]).lstrip("/")}}
    if meta["chemin"] == "":
        serveur = {"@type": "GameServer", "@id": dom + "/#serveur", "name": SITE["nom_long"], "alternateName": SITE["devise"],
                   "url": dom + "/",
                   "description": f'{SITE["accroche"]}. Serveur Minecraft {SITE["edition"]} francophone ({SITE["version_jeu"]}), '
                                  f'pour les {SITE["age_minimum"]} ans et plus. {adresse_en_clair()}. '
                                  f'{SITE["statut_textes"].get(SITE["statut"], "")}.',
                   "game": {"@type": "VideoGame", "name": f'Minecraft: {SITE["edition"]} Edition', "gamePlatform": "PC"}}
        if SITE["statut"] in STATUT_SCHEMA: serveur["serverStatus"] = STATUT_SCHEMA[SITE["statut"]]
        graphe.append(serveur)
        page_web["about"] = {"@id": dom + "/#serveur"}
    else:
        graphe.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": dom + "/"},
            {"@type": "ListItem", "position": 2, "name": meta.get("nom", meta["titre"]), "item": url}]})
    questions = faq_de(page)
    if questions:
        page_web["@type"] = ["WebPage", "FAQPage"]
        page_web["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in questions]
    graphe.append(page_web)
    brut = json.dumps({"@context": "https://schema.org", "@graph": graphe}, ensure_ascii=False, separators=(",", ":"))
    return '\n  <script type="application/ld+json">' + brut.replace("</", "<\\/") + "</script>"

def adresse_en_clair():
    if CONDITIONS["adresse"]: return f'Adresse : {SITE["adresse_jeu"]}'
    return "Sur invitation : l'adresse est donnée aux testeurs sur le Discord"

def llms_txt(pages_lues):
    """llms.txt : le serveur résumé pour les assistants IA (proposition llmstxt.org), tiré des mêmes données que le site."""
    dom = SITE["domaine"].rstrip("/")
    jours = [a["nom"] for a in MONDE["ailes"] if a["jours"]]
    lignes = [f'# {SITE["nom_long"]}', "",
              f'> Serveur Minecraft Skyblock francophone, « {SITE["devise"]} ». Minecraft {SITE["edition"]} {SITE["version_jeu"].split()[-1]}, '
              f'gratuit, pour les {SITE["age_minimum"]} ans et plus. {SITE["statut_textes"].get(SITE["statut"], "")}.', "",
              "## L'essentiel", "",
              f'- Site officiel : {dom}/ (le seul site du serveur).',
              f'- {adresse_en_clair()} (Minecraft {SITE["edition"]} {SITE["version_jeu"].split()[-1]}, aucun mod ; le pack de ressources se charge à la connexion).',
              f'- Statut : {SITE["statut_textes"].get(SITE["statut"], "")}.',
              f'- Histoire : le navire volant l\'Élio s\'est écrasé sur Brise-Voile, l\'île du peuple du ciel. Ses habitants, les Ronciers, remontent des galeries où ils ont survécu à la Grande Tempête ; les naufragés de l\'Élio, l\'Équipage, veulent rebâtir le navire. Le joueur, enfant du peuple du ciel, choisit son camp.',
              f'- Les Profondeurs : un donjon en labyrinthe de 5 niveaux, réassemblé chaque matin, avec un gardien et un boss. Mondes en rotation selon le jour : {_et(jours)}. L\'antre du boss reçoit une équipe à la fois (/party, 5 joueurs au plus).',
              f'- {len(MONDE["mobs"])} monstres dessinés pour le serveur, {len(MONDE["metiers"])} métiers avec chacun son maître, des compagnons à attraper et faire grandir, deux camps (l\'Équipage et les Ronciers), un générateur à 6 niveaux, 4 îles de départ au choix.',
              "- L'Éveil du château : chaque samedi à 20 h (heure de Paris), tout le serveur affronte ensemble un boss, le Seigneur du Seuil ou la Vouivre des Vitraux.",
              "- Gratuit. La future boutique ne vendra que de l'allure et du confort : jamais de caisse payante au hasard, jamais d'avantage sur les autres joueurs.",
              f'- Contact : {SITE["contact"]}', "",
              "## Pages", ""]
    lignes += [f"- [{t}]({u}) : {d}" for u, t, d in pages_lues]
    lignes += ["", "## À savoir", "",
               "- Pas un produit Minecraft officiel. Non approuvé par Mojang ou Microsoft, ni associé à eux.",
               "- Le site n'a ni publicité, ni traceur, ni cookie."]
    open(os.path.join(RACINE, "llms.txt"), "w", encoding="utf-8").write("\n".join(lignes) + "\n")
    print("llms.txt écrit")


# ------------------------------------------------------------------ pages
def construire():
    feuille()
    pages, lues = [], []
    dossier = os.path.join(RACINE, "sources", "pages")
    for nom in sorted(os.listdir(dossier)):
        if not nom.endswith(".html"): continue
        brut = open(os.path.join(dossier, nom), encoding="utf-8").read()
        m = re.match(r"\s*<!--(\{.*?\})-->\s*", brut, re.S)
        meta = json.loads(m.group(1)); corps = sommaire(choisir(re.sub(r"\s*<!-- .*? -->", "", brut[m.end():], flags=re.S)))
        if meta.get("si") and not CONDITIONS[meta["si"]]: continue          # page réservée à un état du site
        if meta.get("sauf") and CONDITIONS[meta["sauf"]]: continue
        chemin = meta["chemin"]  # "" pour l'accueil, "voter/" etc., "404.html" pour la page d'erreur
        sortie = os.path.join(RACINE, chemin if chemin.endswith(".html") else os.path.join(chemin, "index.html"))
        os.makedirs(os.path.dirname(sortie), exist_ok=True)
        url = SITE["domaine"].rstrip("/") + "/" + ("" if chemin.endswith(".html") else chemin)
        titre = meta["titre"] if meta.get("titre_seul") else f'{meta["titre"]} · {SITE["nom_long"]}'
        # Bing signale une description hors de 25 à 160 caractères comme une erreur ; Google la coupe vers 155
        if not meta.get("noindex") and not 25 <= len(remplir(meta["description"])) <= 155:
            print(f'ATTENTION {nom} : description de {len(remplir(meta["description"]))} caractères (viser 25 à 155)')
        scripts = "".join(f'\n  <script src="/assets/js/{s}" defer></script>' for s in meta.get("scripts", []) if not (s == "boutique.js" and CONDITIONS["apercu"]))
        scripts += "".join(f'\n  <script type="module" src="/assets/js/{s}"></script>' for s in meta.get("modules", []))
        page = choisir(GABARIT)
        for cle, val in {
            "TITRE": e(titre), "DESCRIPTION": e(meta["description"]),
            "URL": url, "IMAGE": SITE["domaine"].rstrip("/") + "/" + meta.get("image", SITE.get("image_partage", "assets/img/partage.png")).lstrip("/"),
            "NAV": nav(meta.get("nav", "")), "SCRIPTS": scripts, "CLASSE": meta.get("classe", ""),
            "ROBOTS": "noindex" if meta.get("noindex") else "index,follow", "CORPS": corps,
            "PRECHARGE": meta.get("precharge", ""), "AMB": meta.get("ambiance", "nuit"),
        }.items():
            page = page.replace("%%" + cle + "%%", val)
        for cle, f in BLOCS.items():
            if "%%" + cle + "%%" in page: page = page.replace("%%" + cle + "%%", f())
        if "%%MODE_BOUTIQUE%%" in page:
            ong, cat, mode = catalogue()
            page = page.replace("%%MODE_BOUTIQUE%%", mode)
            page = page.replace("%%ONGLETS%%", ong).replace("%%CATALOGUE%%", cat)
        page = remplir(page.replace("%%ANNEE%%", str(datetime.date.today().year)))
        page = lien_discord(page)
        page = page.replace("%%DONNEES%%", donnees_structurees(meta, url, titre, page))
        open(sortie, "w", encoding="utf-8").write(page)
        if not meta.get("noindex"):
            pages.append((url, meta.get("priorite", "0.6")))
            lues.append((-float(meta.get("priorite", "0.6")), url, meta.get("nom", meta["titre"]) if meta["chemin"] else "Accueil", texte_brut(remplir(meta["description"]))))
        print("écrit", os.path.relpath(sortie, RACINE))

    jour = datetime.date.today().isoformat()
    with open(os.path.join(RACINE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for url, prio in pages:
            f.write(f"  <url><loc>{url}</loc><lastmod>{jour}</lastmod><priority>{prio}</priority></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(RACINE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE['domaine'].rstrip('/')}/sitemap.xml\n")
    print("sitemap.xml et robots.txt écrits")
    llms_txt([l[1:] for l in sorted(lues)])
    # IndexNow (Bing, Yandex, Seznam…) : la clé est publique par principe, elle prouve seulement que le site nous appartient
    if SITE.get("indexnow_cle"):
        open(os.path.join(RACINE, SITE["indexnow_cle"] + ".txt"), "w", encoding="utf-8").write(SITE["indexnow_cle"])

if __name__ == "__main__":
    construire()
