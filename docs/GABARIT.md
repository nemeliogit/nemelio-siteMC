# Le gabarit Nemelio (V2)

Ce site sert aussi de **modèle** pour les autres activités de la marque. Tout ce qui fait « Nemelio » est rangé pour être repris sans tout réécrire : un fichier de jetons, une poignée de composants, trois attributs de mouvement, un moteur 3D sans dépendance.

## 1. Construire et essayer

```
python3 outils/construire.py          # réécrit les pages, la feuille de style, sitemap.xml, robots.txt
python3 -m http.server 8642           # puis http://localhost:8642/
```

- Les pages sources sont dans `sources/pages/*.html`. Leur première ligne est un commentaire JSON : `titre`, `description`, `chemin`, `nav`, `ambiance` (couleur de fond au chargement), `scripts` / `modules`, `precharge`, `noindex`, `image` (image de partage).
- `sources/gabarit.html` habille chaque page (en-tête, pied, méta, polices préchargées).
- La feuille `assets/css/site.css` est l'assemblage de `sources/css/*.css`, dans l'ordre des noms : ne la modifie pas à la main.
- `{{cle}}` est remplacé par une valeur de `donnees/site.json` ; `{{caisses.x}}` et `{{monde.x}}` lisent `caisses.json` et `monde.json`.
- `%%BLOC%%` est remplacé par un bloc rendu depuis les données (accueil : `CHIFFRES`, `SEMAINE`, `BESTIAIRE`, `COMPAGNONS`, `NAUFRAGES`, `CAMPS`, `GENERATEUR` ; serveur : `EQUIPAGE` ; voter : `PISTE_VOTES`, `CAISSES_VOTE` ; boutique : `ONGLETS`, `CATALOGUE`, `MODE_BOUTIQUE` ; pages de texte : `SOMMAIRE`). Les fonctions sont dans `outils/construire.py`, liste `BLOCS`.

## 2. Habiller une autre activité

1. Copier le dépôt.
2. Changer **un seul fichier** pour la charte : `sources/css/00-jetons.css` (couleurs, polices, rythmes, ambiances). Les polices vont dans `assets/fonts/` avec leur licence.
3. Changer les textes dans `sources/pages/` et les réglages dans `donnees/site.json`.
4. Garder ou retirer les scènes 3D (section 5).

## 3. Les couches CSS

| Fichier | Contenu |
|---|---|
| `00-jetons.css` | Couleurs (bois, nuit, toile, laiton, élio, ronce), `--elio-encre` pour l'élio lisible sur fond clair, polices, largeurs, courbes d'animation, ambiances |
| `10-base.css` | Remise à zéro, typographie, focus visible, fond fixe `.fond-scene` qui change de couleur au défilement, grain |
| `20-composants.css` | En-tête (se cache en descendant), menu plein écran sur téléphone, boutons crantés, fiche serveur, cartes, bulles, bords en pixels (`.bord.haut.herbe`, `.roche`), pied |
| `30-mouvement.css` | Fondus entre pages (View Transitions), révélations, titres mot à mot, texte qui s'allume, réglages « mouvement réduit » |
| `40-pages.css` | L'accueil (neuf chapitres) |
| `50-interieur.css` | Le serveur (récit), voter, boutique, pages de texte, 404, repli sans 3D |

## 4. Le mouvement (trois attributs)

Tout est posé par `assets/js/commun.js`, et tout disparaît si le visiteur a demandé moins d'animations (la classe `mvt` n'est pas posée).

- `data-revele` : l'élément entre en fondu quand il arrive à l'écran. Variantes `="gauche"`, `="droite"`, `="zoom"`. Rang dans une série : `style="--i:2"`. En haut de page, l'entrée part dès le premier affichage (sans attendre le script).
- `data-mots` : un titre monte mot par mot.
- `data-allume` : un paragraphe s'allume mot à mot au fil du défilement. `<span class="fort">` (laiton) et `<span class="elio">` (turquoise) gardent leur couleur.
- `data-amb="nuit|ciel|crepuscule|lagon|profondeurs|camp|forge|tempete"` sur une section : le fond de la page glisse vers cette ambiance quand la section passe au milieu de l'écran.
- `data-sortie` : la section reçoit `--sortie` (0 à 1) pendant qu'on la quitte (parallaxe, fondu).

Garde-fou : si `commun.js` ne s'est pas exécuté au bout de 4 s, la classe `mvt` est retirée et tout s'affiche.

## 5. La 3D

- Moteur : `assets/js/3d/moteur.js` (WebGL 2, une seule boucle d'affichage, pause hors écran, qualité adaptée, horloge figée en mouvement réduit). Scènes : `assets/js/3d/scenes.js` (`monterAccueil`, `monterIle`, `monterVitrine`, `monterCamp`).
- Données : `assets/3d/*.nvz` (scènes en blocs, format NVX1 compressé en gzip, décompressé par le navigateur) et `assets/3d/modeles/` (modèles animés tirés des `.bbmodel` du serveur).
- Régénérer : `python3 outils/3d/construire_3d.py [chemin du dépôt nemelio-skyblock]`. Les îles de départ viennent de `sources/3d/iles/*.schem` ; la scène d'accueil, les îlots et le pont du camp sont dessinés par `outils/3d/scene_accueil.py`.
- **Sans carte graphique** (WebGL 2 absent ou rendu logiciel), la page garde les affiches et les photos, et les scènes interactives sont retirées (`html.sans-3d`). Ajouter `?3d` à l'adresse force la 3D pour un essai.
- **Affiches** (images montrées avant la 3D et sans elle, image de partage) : `node outils/affiches/generer.js http://localhost:8642` avec un serveur local lancé. Elles sont rendues par le même moteur, horloge figée : à refaire après tout changement de la scène d'accueil.

## 6. Ce qu'on vérifie avant d'envoyer

- Lighthouse mobile : performance ≥ 90, accessibilité, bonnes pratiques et SEO ≥ 95.
- Aucune requête vers un tiers (polices, images, scripts : tout est servi par le site).
- Téléphone (390 px) : pas de défilement horizontal.
- Mouvement réduit : rien de caché, rien qui bouge.
- Clavier : chaque élément interactif atteignable, focus visible, menu qui se ferme avec Échap.
