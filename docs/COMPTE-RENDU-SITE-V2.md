# Compte rendu · site V2 (11/12/2026)

Session Claude du 11/12/2026, de 18 h 30 à environ 20 h 15 (heure de Paris). Demande du propriétaire : la V1 « fait encore trop IA », il veut une V2 « qui pète », avec fondus et animations, qui serve aussi de modèle pour les futures activités de la marque.

## 1. Résumé

- **Rien n'est en ligne.** Tout est sur la branche `claude/project-thread-m4qedf` de `nemelio-siteMC`, en PR vers `main`. Elle contient la V1 (PR 1 et 2) et la remplace : fusionner seulement sur le « oui » écrit du propriétaire.
- L'accueil devient un site **qu'on descend** : neuf chapitres, le fond change de couleur d'une section à l'autre, et de la **vraie 3D** du serveur (îles, mobs, compagnons, naufragés) dessinée dans la page par un moteur écrit pour Nemelio, sans bibliothèque.
- Toutes les pages sont refaites au même niveau : récit du serveur en quatre actes, voter avec la piste des récompenses et les caisses, boutique en aperçu, pages de texte sur une feuille de toile, 404.
- Lighthouse mobile : performance 98 à 100, accessibilité 96 à 100, bonnes pratiques 100, SEO 100 (404 exclue du SEO, normal).

## 2. Fait

| Élément | Où | Vérifié comment |
|---|---|---|
| Moteur 3D (WebGL 2, une boucle, pause hors écran, qualité adaptée, mouvement réduit) | `assets/js/3d/moteur.js`, `scenes.js` | captures ordinateur et téléphone |
| Scènes depuis les vraies données : îles de départ (schem du serveur), mobs et compagnons (pack, BetterModel), PNJ du camp | `outils/3d/`, `assets/3d/` | rendus comparés aux captures du jeu |
| Données 3D compressées (`.nvz`, gzip décompressé par le navigateur) : 230 Ko → 64 Ko pour l'accueil | `outils/3d/voxels.py`, `moteur.js` | chargement vérifié |
| Affiches pré-rendues (avant la 3D, sans carte graphique, image de partage) | `outils/affiches/`, `assets/img/affiches/`, `assets/img/partage-v2.jpg` | vues |
| Accueil en neuf chapitres, contenu tiré des `config.yml` du serveur | `sources/pages/accueil.html`, `donnees/monde.json` | `monde_depuis_configs.py` |
| Le serveur : épave, registre de bord, tempête, arrivée, guide, FAQ | `sources/pages/serveur.html` | captures |
| Voter : trois gestes, piste des récompenses, caisses avec leurs chances (générées depuis `caisses.json`) | `sources/pages/voter.html`, `outils/construire.py` | captures, chiffres identiques au fichier |
| Boutique en aperçu, règles d'abord, bandeau d'état écrit à la construction | `sources/pages/boutique.html` | captures |
| Pages de texte avec sommaire, 404 animée, crédits à jour | `sources/pages/` | captures |
| Polices Pixelify Sans et Bricolage Grotesque, hébergées, licence OFL jointe | `assets/fonts/` | aucune requête vers un tiers |
| Gabarit documenté pour d'autres activités | `docs/GABARIT.md`, `LISEZMOI.md` | relu |

## 3. Choix faits en route

- **Pas de 3D sur rendu logiciel** : sans carte graphique (ou avec un rendu logiciel comme SwiftShader), la page garde les affiches. Sinon le processeur tourne à plein pour rien. Conséquence : Lighthouse mesure la page sans la 3D (ses machines n'ont pas de carte graphique). Sur un vrai téléphone, la 3D démarre après le chargement, quand le navigateur est libre.
- **Le texte qui s'allume au défilement** (manifeste, récit) laisse les mots pas encore lus très pâles : c'est l'effet voulu, mais l'outil d'accessibilité le compte comme un contraste faible (96 au lieu de 100). Avec le mouvement réduit, tout est lisible d'emblée.
- **Captures du propriétaire** : utilisées avec parcimonie, comme preuves « en jeu » (épave, forge de Bastien, îles, bibliothèque, menus). Les navires (constructions tierces, licence à régler) ne sont pas utilisés.

## 4. Laissé ouvert

- Fichiers de la V1 devenus inutiles, **non supprimés** (règle : rien sans accord) : polices Inter et Silkscreen, `assets/img/scene/`, `assets/img/jeu/compagnon-*`, `pnj-*`, `profondeurs-*`, `menu-ile.webp`, `assets/img/partage.png`, `outils/generer_scene.py`, `generer_partage.py`. À retirer quand le propriétaire le dit.
- Sous-domaine `mc.nemelio.fr` et `play.nemelio.fr` : rien touché au DNS.
- Discord : le lien s'affichera tout seul dès qu'il sera mis dans `donnees/site.json`.
- La bêta fermée ne permet pas encore de vraies captures avec des joueurs : à refaire à l'ouverture.

## 5. Suite

1. le propriétaire regarde les aperçus et la PR, dit ce qui ne va pas.
2. Après son « oui » écrit : fusion dans `main`, puis réglage du domaine.
3. Quand le spawn sera construit : remplacer la scène d'accueil par le vrai Brise-Voile (`outils/3d/scene_accueil.py`) et refaire les affiches.
