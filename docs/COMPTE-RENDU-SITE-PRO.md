# Compte rendu · refonte professionnelle du site (11/12/2026)

Session Claude du 11/12/2026, de 17 h 53 à environ 19 h 30 (heure de Paris). Brief : `PROMPT-SITE-PRO.md` du propriétaire.

## 1. Résumé

- Rien n'est en ligne : tout est sur la branche `claude/site-pro` de `nemelio-siteMC`, en PR vers `main`, à fusionner seulement sur le « oui » écrit du propriétaire.
- Le site visé est **mc.nemelio.fr** et non `nemelio.fr` : ce domaine sert déjà l'autre site du propriétaire (Cloudflare Workers, formation et atelier). Le sous-domaine attend encore la confirmation du propriétaire.
- 9 pages dans la charte (accueil animé, serveur, voter, boutique en aperçu, règlement, mentions légales, confidentialité, crédits, 404), Lighthouse mobile de 90 à 100.
- Le vote est préparé « comme si » : données, sites retenus, textes, bannières, script du serveur (non lancé), checklist du jour J.
- La boutique est un **aperçu sans vente** : le propriétaire n'a pas de SIRET et ne vend rien pour l'instant (message du 11/12, 18 h 13).

## 2. Fait

| Élément | Où | État | Vérifié comment |
|---|---|---|---|
| Scène d'accueil (île, épave de l'Élio, îlots, étoiles, nuages, lucioles, parallaxe) | `index.html`, `assets/js/accueil.js`, images de `outils/generer_scene.py` | en PR | captures ordinateur et téléphone, mouvement réduit respecté (CSS + JS) |
| Pages serveur, voter, boutique, règlement, mentions, confidentialité, crédits, 404, merci | `sources/pages/` → `*/index.html` | en PR | captures, Lighthouse |
| Réglages et catalogues en fichiers | `donnees/site.json`, `vote.json`, `caisses.json`, `boutique.json` | en PR | `LISEZMOI.md` |
| Lots des caisses identiques au plugin | `outils/caisses_depuis_config.py` | en PR | `--verifier` : OK contre le `config.yml` de `main` de nemelio-skyblock |
| Polices locales (Silkscreen, Inter, OFL jointe), aucun tiers, aucun cookie | `assets/fonts/` | en PR | Lighthouse « bonnes pratiques » 100 |
| SEO : titres, descriptions, Open Graph, image de partage, sitemap, robots, manifeste, favicons | gabarit, `outils/construire.py` | en PR | Lighthouse SEO 100 |
| Bannières des sites de vote 468×60 et 728×90 | `docs/vote/` | en PR | vues |
| Script du jour J | nemelio-skyblock, `scripts/deploiement/2026-12-12-sites-vote.ps1` | **préparé, non lancé** | ASCII vérifié ; pas exécuté (pas de PowerShell ni de serveur ici) |

## 3. Décisions

| Décision | Avec qui | DEC |
|---|---|---|
| Boutique d'abord sans vrais paiements | le propriétaire, 11/12 18 h 06 (« 1. Oui suggestion ») puis 18 h 13 (« Je ne vend rien pour l'instant ») | DEC-60 |
| Site Minecraft sur `mc.nemelio.fr`, `nemelio.fr` reste à l'autre site | recommandation appliquée faute de réponse | DEC-61 (à confirmer) |
| Mentions légales d'éditeur non professionnel anonyme, contact `contact@nemelio.fr` | le propriétaire, 18 h 06 (adresse) et 18 h 13 (pas de nom, pas de vente) | DEC-62 |
| Élios vendus (aperçu), cosmétiques achetés en Élios en jeu | le propriétaire, 18 h 06 (« Rajoute la vente d'élio ») | DEC-63 |
| Caisses au hasard payées en Élios | **ouvert** (carte de décision ; recommandation : non) | — |
| Pas de mesure d'audience, bandeau « Bêta fermée » | le propriétaire, 18 h 06 (« 8. Oui », « 9. ok ») | DEC-60 |

## 4. PR et branches

- `nemeliogit/nemelio-siteMC` : branche `claude/site-pro`, base `claude/credits-site` (PR 1, crédits repris dans la page Crédits). PR vers `main` : voir la description de la PR.
- `nemeliogit/nemelio-skyblock` : branche `claude/project-thread-cpmzz2`, script du jour J, fiche de passation, décisions.

## 5. Contrôle qualité

Lighthouse 12, profil mobile, serveur local **sans compression** (GitHub Pages compresse : scores en ligne au moins aussi bons) :

| Page | Performance | Accessibilité | Bonnes pratiques | SEO |
|---|---|---|---|---|
| Accueil | 90 | 100 | 100 | 100 |
| Voter | 99 | 100 | 100 | 100 |
| Boutique | 95 | 100 | 100 | 100 |
| Serveur | 98 | 95 avant corrections de contraste, non remesuré | 100 | 100 |
| Mentions légales | 99 | 100 | 100 | 100 |

Captures : `docs/apercus/` (ordinateur 1 200 px et téléphone 390 px de chaque page).

**Comparaison franche** : face aux gros serveurs (Hypixel, et Lostgard que le propriétaire a pris en modèle), le site est au niveau sur la charte, la vitesse, la clarté de la boutique et le légal. Il est **en dessous** sur trois points : aucune vraie capture du jeu en beauté (les images actuelles sont des aperçus de construction), pas de nombre de joueurs en direct, pas encore de Discord. Le titre en police pixel se lit bien en grand mais fatigue sur trois lignes : à revoir si le propriétaire le trouve trop chargé. Je n'ai pas comparé visuellement Hypixel et les grands serveurs français page à page, pour ménager le quota.

## 6. Boutique

Mode `apercu` (boutons « Bientôt »), aucun prestataire ouvert. Prestataire recommandé : Tebex (`docs/boutique/PAIEMENTS.md`). Catalogue et commandes de livraison manquantes : `docs/boutique/CATALOGUE.md`. Parcours de paiement codé pour l'API Headless de Tebex, **non testé**.

## 7. Vote

Sites retenus et pourquoi : `docs/vote/SITES-DE-VOTE.md`. Aucune inscription faite (pas d'adresse publique). Données : `donnees/vote.json`. Bloc YAML : `docs/vote/sites-vote.yml`. Script : nemelio-skyblock `scripts/deploiement/2026-12-12-sites-vote.ps1` (**non lancé**). Checklist : `docs/vote/JOUR-J.md`. Votes en direct : proposition dans `docs/vote/STATISTIQUES.md`, non activée.

## 8. Accès et comptes

Aucun compte créé. Domaine et DNS : Cloudflare, compte du propriétaire. GitHub Pages : compte `nemeliogit`. Clé publique et jetons Votifier : sur l'AM16 seulement (`server\plugins\NemelioVote\`). Aucun secret dans les dépôts.

## 9. Reste à faire

1. le propriétaire : confirmer `mc.nemelio.fr`, puis donner son « oui » pour la fusion (2 min).
2. le propriétaire : DNS chez Cloudflare (`docs/procedures/DNS-ET-MISE-EN-LIGNE.md`, 15 min) et port public du tunnel playit pour `play.nemelio.fr`.
3. Claude : fusion, `CNAME`, vérification en ligne (30 min après le « oui »).
4. le propriétaire : créer le Discord (12/12) ; Claude : mettre son adresse dans `donnees/site.json`.
5. le propriétaire : captures (`docs/CAPTURES-A-FAIRE.md`) ; Claude : les intégrer.
6. Plus tard : statut, CGV (`sources/brouillons/cgv.html`), compte Tebex, commandes de livraison dans les plugins (session plugins).
7. Jour J du vote : `docs/vote/JOUR-J.md`.

## 10. Procédures

- `docs/procedures/DNS-ET-MISE-EN-LIGNE.md` (site et `play.nemelio.fr`)
- `docs/vote/SITES-DE-VOTE.md` (inscription site par site) et `docs/vote/JOUR-J.md`
- `docs/boutique/PAIEMENTS.md` (prestataire, quand la vente ouvrira)

## 11. Risques

- Juridique : CGV en brouillon avec des champs `[À COMPLÉTER]` (identité du vendeur, date, médiateur) ; à faire relire avant toute vente. Les mentions légales anonymes ne valent que tant que rien n'est vendu.
- Mojang : la phrase « PAS UN PRODUIT MINECRAFT OFFICIEL… » est dans le pied de page de toutes les pages ; un contact qui n'est pas un Discord est fourni.
- DNS : ne jamais toucher aux enregistrements mail ni à `nemelio.fr` lui-même.
- Le `config.yml` posé sur le serveur peut différer de celui de `main` (le plugin n'écrase pas un config existant) : relancer `caisses_depuis_config.py --verifier` sur la copie du serveur avant le jour J.

## 12. Écarts avec le brief

- Pas de mise en ligne sur `nemelio.fr` : le domaine sert un autre site.
- Pas de paiement en bac à sable : pas de compte Tebex, et le propriétaire ne vend rien pour l'instant.
- Pas de bouton « Boutique du serveur » ajouté au `/is menu` : les boutons de `nemelio-menus` lancent une commande, pas une adresse web. Proposition : case 43 (colonne Commerce), commande à créer qui envoie le lien dans le chat (lot plugins).
- La copie du site dans `site/` de nemelio-skyblock n'est pas refaite : `nemelio-siteMC` devient la source, une note le dit dans `site/LISEZMOI.md` (éviter deux copies qui divergent).
- Pas de comparaison visuelle page à page avec Hypixel et les grands serveurs français.
