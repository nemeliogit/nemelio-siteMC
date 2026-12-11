# Site Nemelio Skyblock

Site statique servi par GitHub Pages (gratuit, aucune facture possible, DEC-34). Pas de framework : HTML, CSS et un peu de JavaScript. Polices et images servies par le site lui-même (aucune requête vers un tiers, pas de cookie).

## Changer quelque chose sans toucher au code

| Je veux changer… | J'ouvre | Puis |
|---|---|---|
| L'adresse de jeu, la version, le statut (bêta, ouvert), le lien Discord | `donnees/site.json` | `python outils/construire.py` |
| Un prix, un article de la boutique, le mode (aperçu, test, réel), le jeton public Tebex | `donnees/boutique.json` | `python outils/construire.py` |
| Un site de vote (ajouter, activer, adresse) | `donnees/vote.json` | rien : la page le lit directement |
| Les lots des caisses ou les récompenses de vote | le `config.yml` de nemelio-vote (dépôt nemelio-skyblock) | `python outils/caisses_depuis_config.py <chemin du config.yml>` |
| Le texte d'une page | `sources/pages/<page>.html` | `python outils/construire.py` |
| L'en-tête ou le pied de toutes les pages | `sources/gabarit.html` | `python outils/construire.py` |

`construire.py` réécrit les pages (`index.html`, `voter/index.html`…), `sitemap.xml` et `robots.txt`. Il ne demande que Python 3. Ne modifie pas les `index.html` à la main : ils seraient écrasés.

Dans les sources, `{{adresse_jeu}}` (ou toute autre clé de `site.json`) est remplacé par sa valeur.

## Dossiers

- `sources/` : gabarit et texte des pages. `donnees/` : réglages et catalogues (JSON). `assets/` : CSS, JS, polices (avec leurs licences), images.
- `outils/` : scripts rejouables (`construire.py`, `generer_scene.py` pour la scène d'accueil, `generer_icones.py`, `generer_partage.py`, `caisses_depuis_config.py`).
- `docs/` : procédures pour le propriétaire, vote, boutique, compte rendu. Aucun secret.

## Essayer en local

`python -m http.server 8642` dans ce dossier, puis http://localhost:8642/.

## Règles

- Aucun secret ici (dépôt public) : pas de clé privée Tebex, pas de jeton Votifier, pas d'adresse IP privée.
- Pas de Google Fonts, pas d'analytics, pas de CDN.
- `prefers-reduced-motion` respecté : la scène ne bouge plus si le visiteur le demande.
