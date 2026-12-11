"""Prévient les moteurs IndexNow (Bing, Yandex, Seznam, Naver) que les pages du site ont changé.

Usage, après une publication sur main : python outils/indexnow.py
Lit la clé dans donnees/site.json (indexnow_cle, publique par principe : le fichier <clé>.txt à la racine
du site prouve que le site est à nous) et les adresses dans sitemap.xml. N'envoie rien d'autre.
Si le réseau refuse, le script affiche les adresses à ouvrir dans un navigateur.
"""
import json, os, re, urllib.request, urllib.parse

RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = json.load(open(os.path.join(RACINE, "donnees", "site.json"), encoding="utf-8"))
cle, dom = SITE["indexnow_cle"], SITE["domaine"].rstrip("/")
urls = re.findall(r"<loc>(.*?)</loc>", open(os.path.join(RACINE, "sitemap.xml"), encoding="utf-8").read())
corps = json.dumps({"host": urllib.parse.urlparse(dom).hostname, "key": cle,
                    "keyLocation": f"{dom}/{cle}.txt", "urlList": urls}).encode()
try:
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=corps,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    print("IndexNow :", urllib.request.urlopen(req, timeout=20).status, f"({len(urls)} adresses)")
except Exception as err:
    print("Envoi impossible d'ici :", err)
    for u in urls:
        print(f"https://api.indexnow.org/indexnow?url={urllib.parse.quote(u, safe='')}&key={cle}")
