# Compte rendu : mise en ligne du site (11/12/2026)

Le site est en ligne sur **https://mc.nemelio.fr** depuis le 11/12/2026 à 22 h 56 (heure de Paris), en HTTPS depuis 23 h 42. Hébergement GitHub Pages (branche `main`, fichier `CNAME`). Création du site V2 : `docs/COMPTE-RENDU-SITE-V2.md` ; audit : `docs/AUDIT-SITE-V2.md`.

## Ce qui a été fait (heures de Paris, la plus récente en haut)

| Heure | Étape | Qui |
|---|---|---|
| 23 h 58 | Bing Webmaster Tools : site et plan du site importés depuis Search Console | le propriétaire (connexion) et Claude |
| 23 h 55 | Google Search Console : propriété préfixe `https://mc.nemelio.fr/` validée par fichier HTML (PR 5), plan du site accepté, indexation demandée pour `/` et `/serveur/` | le propriétaire (connexion) et Claude |
| 23 h 45 | IndexNow : 8 pages envoyées, réponse 200 | Claude |
| 23 h 43 | PR 4 : données structurées schema.org, `llms.txt`, clé IndexNow | Claude |
| 23 h 42 | « Enforce HTTPS » coché dans GitHub Pages | le propriétaire |
| vers 23 h 30 | Domaine `nemelio.fr` vérifié dans le compte GitHub (TXT `_github-pages-challenge-nemeliogit`) | le propriétaire |
| 23 h 09 | Cloudflare : `CNAME mc → nemeliogit.github.io`, nuage gris | le propriétaire |
| 22 h 56 | PR 3 fusionnée (V2 + `CNAME`), PR 1 et 2 incluses | Claude |

Rien d'autre n'a été touché : ni `nemelio.fr` (l'autre site), ni les enregistrements des mails (MX, SPF, DKIM, DMARC), ni le serveur de jeu.

## À savoir pour la suite

- La propriété Search Console est un **préfixe d'URL** (`https://mc.nemelio.fr/`), pas le domaine entier : elle ne mélange pas l'autre site de `nemelio.fr`. Le fichier `google8f61b9ee96448ffc.html` à la racine garde la validation : ne pas le supprimer.
- Après une grosse mise à jour : `python outils/indexnow.py` (si le réseau du conteneur refuse, le script affiche les adresses à ouvrir dans un navigateur).
- Les réglages du dépôt (lien « site web » de la page GitHub) ne sont pas modifiables depuis un conteneur Claude : à faire par le propriétaire.
- Le site n'a aucun traceur : les seules statistiques sont celles de Search Console et de Bing (recherches qui mènent au site).

## Reste à faire

1. le propriétaire : lien `https://mc.nemelio.fr` dans « About » du dépôt ; essai de la 3D sur téléphone.
2. Avec le Discord : son lien dans `donnees/site.json` (`liens.discord`), puis reconstruire et publier sur accord ; le lien du site dans la description du Discord.
3. À l'ouverture du serveur : `play.nemelio.fr`, statut « ouvert » dans `site.json`, inscriptions sur les sites de vote (`docs/vote/JOUR-J.md`).
4. Dans une semaine : relire Search Console et Bing (pages indexées, erreurs).
5. À décider par le propriétaire : retirer les fichiers inutilisés de la V1 ; ne plus servir `/boutique/merci/` tant que la boutique est un aperçu.
