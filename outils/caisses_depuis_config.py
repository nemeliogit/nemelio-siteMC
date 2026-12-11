"""Recopie les récompenses de vote et les lots des caisses depuis le config.yml de nemelio-vote
vers donnees/caisses.json, ou vérifie que les deux disent la même chose.

  python outils/caisses_depuis_config.py <chemin/vers/nemelio-vote/config.yml>            -> écrit donnees/caisses.json
  python outils/caisses_depuis_config.py <chemin/vers/nemelio-vote/config.yml> --verifier -> compare, code 1 si écart

Besoin : Python 3 et PyYAML (pip install pyyaml).
"""
import json, os, sys
import yaml

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CIBLE = os.path.join(R, "donnees", "caisses.json")
COMMENT = {"tonneau": "À chaque vote", "malle": "Tous les 7 votes, ou 3 % au tonneau", "capitaine": "Tous les 30 votes, ou 2 % à la malle"}

def extraire(cfg):
    caisses = []
    for cle, c in cfg["crates"].items():
        lots = [{"nom": l["nom"], "chance": l["chance"], "annonce": bool(l.get("annonce"))} for l in c["lots"].values()]
        caisses.append({"id": cle, "nom": c["nom"], "couleur": c.get("couleur", "#D2B27A"), "cle": c["cle"]["nom"],
                        "description_cle": c["cle"].get("description", ""), "obtenir": COMMENT.get(cle, ""), "lots": lots})
    v = cfg["vote"]
    return {
        "_aide": "Généré par outils/caisses_depuis_config.py depuis plugins/nemelio-vote/src/main/resources/config.yml (dépôt nemelio-skyblock). Ne pas modifier à la main : changer le config.yml, puis relancer le script.",
        "delai_heures": cfg.get("delai-heures", 20),
        "par_vote": {"cles": v.get("cles", {}), "commandes": v.get("commandes", [])},
        "paliers": v.get("paliers", []),
        "vote_party": {"objectif": cfg["vote-party"]["objectif"], "commandes": cfg["vote-party"]["commandes"]},
        "caisses": caisses,
    }

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    cfg = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
    neuf = extraire(cfg)
    for c in neuf["caisses"]:
        total = sum(l["chance"] for l in c["lots"])
        if abs(total - 100) > 0.01:
            print(f"ATTENTION : les chances de « {c['nom']} » font {total} %, pas 100 %.")
    if "--verifier" in sys.argv:
        actuel = json.load(open(CIBLE, encoding="utf-8"))
        actuel.pop("_aide", None); neuf.pop("_aide", None)
        if actuel == neuf:
            print("OK : donnees/caisses.json correspond au config.yml."); return
        print("ÉCART entre donnees/caisses.json et le config.yml : relancer sans --verifier."); sys.exit(1)
    json.dump(neuf, open(CIBLE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("écrit donnees/caisses.json")

main()
