"""Recopie le contenu du jeu (compagnons, raretés, Profondeurs, bestiaire, naufragés, métiers, camps, générateur)
depuis les config.yml des plugins (dépôt nemelio-skyblock) vers donnees/monde.json, que lit le site.

  python outils/monde_depuis_configs.py <dossier du dépôt nemelio-skyblock>             -> écrit donnees/monde.json
  python outils/monde_depuis_configs.py <dossier du dépôt nemelio-skyblock> --verifier  -> compare, code 1 si écart

Le site dit ainsi exactement ce que dit le serveur : un nom, une réplique ou un jour de rotation se change dans le
config.yml du plugin, puis on relance ce script et outils/construire.py. Besoin : Python 3 et PyYAML.
Les textes propres au site (accroches, descriptions courtes) sont dans donnees/monde-textes.json.
"""
import json, os, sys
import yaml

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CIBLE = os.path.join(R, "donnees", "monde.json")
TEXTES = os.path.join(R, "donnees", "monde-textes.json")
JOURS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
PNJ_VITRINE = ["nok", "grelot", "capitaine", "bastien", "maiwenn", "oriel", "gaspard"]
MINERAIS = {"COAL": "Charbon", "COPPER": "Cuivre", "IRON": "Fer", "GOLD": "Or", "REDSTONE": "Redstone", "LAPIS": "Lapis",
            "DIAMOND": "Diamant", "EMERALD": "Émeraude", "ANCIENT_DEBRIS": "Débris antiques", "QUARTZ": "Quartz"}


def cfg(racine, plugin):
    return yaml.safe_load(open(os.path.join(racine, "plugins", plugin, "src", "main", "resources", "config.yml"), encoding="utf-8"))


def extraire(racine):
    t = json.load(open(TEXTES, encoding="utf-8"))
    comp, best, donj, pnj, met, gen = (cfg(racine, p) for p in ("nemelio-compagnons", "nemelio-bestiaire", "nemelio-donjons",
                                                               "nemelio-pnj", "nemelio-metiers", "nemelio-generateur"))
    r = comp["rarete"]
    especes = []
    for cle, e in comp["especes"].items():
        especes.append({"id": cle, "nom": e["nom"], "couleur": e.get("couleur", "#EDE3CC"), "aile": e.get("aile"),
                        "talent": {"nom": e["talent"]["nom"], "description": e["talent"]["description"], "chances": e["talent"]["chances"]},
                        "modele": e.get("modele", cle), **t["compagnons"].get(cle, {})})
    for cle, e in t["compagnons_a_venir"].items():
        especes.append({"id": cle, "a_venir": True, **e})
    noms_ailes = {k: a["nom"] for k, a in donj["ailes"].items()}
    ailes = []
    for cle, a in donj["ailes"].items():
        b = best["ailes"].get(cle)
        niveaux = []
        if b:
            for n, lst in sorted(b["niveaux"].items()):
                ids = [x.split()[0] for x in lst]
                niveaux.append({"niveau": int(n), "mobs": ids})
        ailes.append({"id": cle, "nom": (b or {}).get("nom", a["nom"]), "jours": [JOURS.index(j) for j in a.get("jours", [])],
                      "niveaux": niveaux, "gardien": b and b.get("gardien"), "boss": b and b.get("boss"),
                      "gardien_niveaux": best.get("apparitions", {}).get("gardien-niveaux", []), **t["ailes"].get(cle, {})})
    mobs = {k: {"nom": m["nom"], "pv": m.get("pv"), "boss": bool(m.get("boss")), **t["mobs"].get(k, {})} for k, m in best["mobs"].items()}
    naufrages = []
    for cle in PNJ_VITRINE:
        p = pnj["pnj"][cle] if "pnj" in pnj else pnj[cle]
        naufrages.append({"id": cle, "nom": p["nom"], "couleur": p.get("couleur", "#C48D3F"), "bulles": p.get("bulles", []),
                          "modele": p.get("modele") or "pnj_" + cle, **t["naufrages"].get(cle, {})})
    camps = []
    for cle, c in met["menu"]["camps"].items() if "menu" in met else met["camps"].items():
        camps.append({"id": cle, "nom": c["nom"], "lignes": c.get("lignes", []), "metiers": c.get("metiers", []), **t["camps"].get(cle, {})})
    metiers = [{"id": k, "nom": m["nom"], "maitre": m.get("maitre-nom", ""), **t["metiers"].get(k, {})} for k, m in met["metiers"].items()]
    niveaux_gen = []
    for n, blocs in sorted(gen["niveaux"].items(), key=lambda kv: int(kv[0])):
        tot = sum(blocs.values()) or 1
        pierre = sum(v for b, v in blocs.items() if b in ("COBBLESTONE", "STONE", "COBBLED_DEEPSLATE", "DEEPSLATE"))
        nouveaux = []
        for b in blocs:
            for k, nom in MINERAIS.items():
                if b.startswith(k) or b == "DEEPSLATE_" + k + "_ORE" or b == k + "_ORE":
                    if nom not in nouveaux: nouveaux.append(nom)
        niveaux_gen.append({"niveau": int(n), "minerais": round(100 * (tot - pierre) / tot), "liste": nouveaux})
    return {
        "_aide": "Généré par outils/monde_depuis_configs.py depuis les config.yml des plugins (dépôt nemelio-skyblock) et donnees/monde-textes.json. Ne pas modifier à la main.",
        "raretes": [{"nom": nm, "couleur": c, "captures": s} for nm, c, s in zip(r["noms"], r["couleurs"], r["seuils"])],
        "captures_par_jour": comp["captures"]["par-jour"], "places_ecurie": comp["captures"]["places"],
        "compagnons": especes, "ailes": ailes, "mobs": mobs, "naufrages": naufrages, "camps": camps, "metiers": metiers,
        "generateur": niveaux_gen,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    d = extraire(sys.argv[1])
    texte = json.dumps(d, ensure_ascii=False, indent=1)
    if "--verifier" in sys.argv:
        actuel = open(CIBLE, encoding="utf-8").read() if os.path.exists(CIBLE) else ""
        if actuel.strip() != texte.strip(): print("ÉCART : donnees/monde.json ne correspond plus aux config.yml. Relancer sans --verifier."); sys.exit(1)
        print("OK : le site et les config.yml disent la même chose."); sys.exit(0)
    open(CIBLE, "w", encoding="utf-8").write(texte + "\n")
    print("écrit", CIBLE, len(texte), "octets")
