# Site Nemelio Skyblock

Site statique servi par GitHub Pages (gratuit, aucune facture possible, DEC-34). Adresse : https://mc.nemelio.fr (fichier `CNAME` ; enregistrement `CNAME mc → nemeliogit.github.io` dans Cloudflare, nuage gris). Ce qui est sur `main` est en ligne. Pas de framework : HTML, CSS et un peu de JavaScript. Polices et images servies par le site lui-même (aucune requête vers un tiers, pas de cookie).

## Changer quelque chose sans toucher au code

| Je veux changer… | J'ouvre | Puis |
|---|---|---|
| L'adresse de jeu, la version, le statut (bêta, ouvert), le lien Discord | `donnees/site.json` | `python outils/construire.py` |
| **Ouvrir le serveur** : passer de la bêta à l'ouverture | `donnees/site.json` : `statut` = `ouvert`, puis `adresse_active` = `true` quand l'adresse de jeu répond | `python outils/construire.py` (boutons Jouer, Voter et Copier reviennent partout) |
| Une entrée du journal de bord | `sources/pages/journal.html` (une par semaine, la plus récente en haut) | `python outils/construire.py` |
| Un prix, un article de la boutique, le mode (aperçu, test, réel), le jeton public Tebex | `donnees/boutique.json` | `python outils/construire.py` |
| Un site de vote (ajouter, activer, adresse) | `donnees/vote.json` | rien : la page le lit directement |
| Les lots des caisses ou les récompenses de vote | le `config.yml` de nemelio-vote (dépôt nemelio-skyblock) | `python outils/caisses_depuis_config.py <chemin du config.yml>` |
| Le texte d'une page | `sources/pages/<page>.html` | `python outils/construire.py` |
| Les mobs, mondes des Profondeurs, compagnons, naufragés, métiers et camps affichés sur l'accueil | les `config.yml` des plugins (dépôt nemelio-skyblock) et `donnees/monde-textes.json` | `python outils/monde_depuis_configs.py <chemin de nemelio-skyblock>` puis `python outils/construire.py` |
| Les modèles 3D (mobs, compagnons, naufragés) | le pack et `modeles/bettermodel/*.bbmodel` du dépôt nemelio-skyblock | `python outils/3d/mobs.py <chemin de nemelio-skyblock>` et `python outils/3d/modeles.py <dossier des .bbmodel>` |
| Les couleurs, les polices | `sources/css/00-jetons.css` | `python outils/construire.py` |
| Les scènes 3D, les affiches | voir `docs/GABARIT.md` | |
| L'en-tête ou le pied de toutes les pages | `sources/gabarit.html` | `python outils/construire.py` |

**Version du jeu reflétée au 25/12/2026** : branche `claude/project-thread-e3ola2` de nemelio-skyblock (quatre mondes, 48 monstres montrés, huit caisses).

**Quelle branche de nemelio-skyblock ?** Tant que `main` de nemelio-skyblock est en retard sur le serveur de test, ne lis pas `main` : demande au propriétaire quelle branche reflète le jeu, ou lis le `ETAT.md` des branches récentes (`git log -1` de chaque branche `claude/…`). Si un document de conception et un `config.yml` se contredisent, le `config.yml` a raison. Volée de corrections n° 1 (12/12/2026) : branche `claude/project-thread-kgsht4`, commit `79040cb`.

`construire.py` réécrit les pages (`index.html`, `voter/index.html`…), `sitemap.xml` et `robots.txt`. Il ne demande que Python 3. Ne modifie pas les `index.html` à la main : ils seraient écrasés.

Dans les sources, `{{adresse_jeu}}` (ou toute autre clé de `site.json`) est remplacé par sa valeur.

**Ce qui n'est pas en ligne.** Le dépôt est public, mais `_config.yml` écarte du site `docs/`, `outils/`, `sources/`, `LISEZMOI.md` et `README.md`. En mode `apercu`, ni les articles, ni les prix, ni la page « Paiement validé » ne sont construits.

**Anonymat.** Aucun nom de personne, adresse courriel privée ni chemin de disque personnel dans ce dépôt, ni dans les commits (auteur : adresse `noreply` de GitHub).

## Dossiers

- `sources/` : gabarit et texte des pages. `donnees/` : réglages et catalogues (JSON). `assets/` : CSS, JS, polices (avec leurs licences), images.
- `outils/` : scripts rejouables (`construire.py`, `caisses_depuis_config.py`, `monde_depuis_configs.py`, `3d/` pour les scènes en blocs et les modèles, `affiches/` pour les images de secours et de partage, `generer_icones.py`). `generer_scene.py` et `generer_partage.py` fabriquaient les images de la V1 : plus utilisés.
- Le gabarit (jetons, composants, mouvement, 3D) et comment le reprendre pour une autre activité : `docs/GABARIT.md`.
- `docs/` : procédures pour le propriétaire, vote, boutique, compte rendu. Aucun secret.

## Référencement (Google, Bing, assistants IA)

- Chaque page indexée porte ses données structurées schema.org (site, serveur, FAQ de la page du serveur, fil d'Ariane), et `llms.txt` résume le serveur pour les IA : tout est écrit par `construire.py` depuis `donnees/`, rien à toucher à la main.
- Après une publication importante : `python outils/indexnow.py` prévient Bing et les autres moteurs IndexNow (clé publique `indexnow_cle` de `site.json`).
- Statistiques de recherche (sans traceur sur le site) : Google Search Console et Bing Webmaster Tools, propriété `https://mc.nemelio.fr/`. Le fichier `google8f61b9ee96448ffc.html` à la racine prouve à Google que le site est à nous : ne pas le supprimer.

## Essayer en local

`python -m http.server 8642` dans ce dossier, puis http://localhost:8642/.

## Règles

- Aucun secret ici (dépôt public) : pas de clé privée Tebex, pas de jeton Votifier, pas d'adresse IP privée.
- Pas de Google Fonts, pas d'analytics, pas de CDN.
- `prefers-reduced-motion` respecté : plus rien ne bouge ni ne se cache si le visiteur le demande.
- Sans carte graphique, la 3D laisse la place à des affiches pré-rendues : le site reste complet.
