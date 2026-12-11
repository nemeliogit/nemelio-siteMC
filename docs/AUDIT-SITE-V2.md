# Audit du site V2 (11/12/2026, 23 h, heure de Paris)

Relecture du site V2 (PR 3, branche `claude/project-thread-m4qedf`) demandée par le propriétaire avant l'étape suivante. Rien n'est en ligne, rien n'a été fusionné.

## 1. Ce qui a été contrôlé

| Contrôle | Comment | Résultat |
|---|---|---|
| Erreurs et liens | Robot sur les 10 pages, ordinateur et téléphone (390 px), 3D forcée sur l'accueil | Aucune erreur JavaScript ni console, aucune ressource en erreur, aucune ancre manquante, un seul `h1` par page, toutes les images ont un texte alternatif, aucun identifiant en double |
| Débordement sur téléphone | Largeur de page mesurée sur chaque page | 390 px partout, rien ne déborde |
| Lighthouse mobile | Lighthouse 12, serveur compressé local | Accueil 98 à 99 / 96 / 100 / 100 ; récit 98 / 96 / 100 / 100 ; voter, boutique, règlement, mentions, confidentialité, crédits : 100 partout ; 404 : SEO 69 (normal, la page est `noindex`) |
| Accessibilité | Clavier, contour de focus, menu qui se ferme à Échap, mouvement réduit | Ordre de tabulation correct, rien de caché en mouvement réduit |
| Sans carte graphique | Chromium sans WebGL | Le site passe en repli (affiches fixes), pages cohérentes |
| Faits du site | Chaque phrase de jeu comparée aux `config.yml` de `nemelio-skyblock` (`main`) | Voir section 2 |
| Publication | Dépôt `nemelio-siteMC` | `main` ne contient que l'ancienne page ; pas de fichier `CNAME` ; réglages GitHub Pages pas lisibles d'ici (accès refusé par le réseau du conteneur) |

## 2. Corrigé pendant l'audit

- **Bestiaire** : le Gardien était affiché après le niveau 4 alors qu'il garde le niveau 3 (`apparitions.gardien-niveaux` du bestiaire). L'ordre vient maintenant de la config : Niv. 1, 2, 3, Gardien, Niv. 4, Boss. `outils/monde_depuis_configs.py` lit ce champ, `donnees/monde.json` régénéré.
- **Boutique en aperçu** : la fenêtre d'achat (et son lien vers `/cgv/`, page qui n'existe pas encore) n'est plus servie tant que `boutique.json` est en mode `apercu`. Elle revient seule en mode test ou vente.
- **Textes sans preuve retirés** : « le chat est modéré » (aucun plugin de modération sur le serveur), « sons » dans le pack (le pack n'en contient pas). Remplacés par ce qui est vrai : le règlement, les icônes.
- **Précisions** : la boussole du camp est en case 9 (ou `/camp`) ; la vote party récompense chaque joueur connecté, pas « tout le monde ».

## 3. Limites connues (pas des erreurs)

- **La 3D n'est mesurée que sur processeur** : Lighthouse tourne sans vraie carte graphique, la 3D y est donc coupée. Elle a été vue fluide en capture, mais pas sur un vrai téléphone. À essayer sur le téléphone du propriétaire avant l'ouverture.
- **Accessibilité 96 sur l'accueil et le récit** : ce sont les mots volontairement estompés qui s'allument au défilement (`data-allume`). Lisibles une fois allumés ; c'est un choix de mise en scène.
- **Fichiers de la V1 laissés en place** : polices Inter et Silkscreen, images `assets/img/scene/`, quelques images `assets/img/jeu/`, `assets/img/partage.png`, deux scripts. Inutilisés, à retirer seulement avec l'accord du propriétaire (règle « ne rien supprimer sans demander »).
- **Réglages GitHub Pages** : pas vérifiables depuis ici. À regarder au moment de publier.

## 4. Leviers, par ordre d'effet

1. **De vraies images en jeu avec des joueurs**, dès que le serveur ouvre : c'est ce qui manque le plus face aux gros serveurs. Le site est prêt à les recevoir (`assets/img/jeu/`, textes alternatifs dans les sources).
2. **Une vidéo courte** (30 à 45 s) : survol de l'île, un donjon, le camp. Hébergée sur le site (pas de lecteur tiers), en remplacement de l'affiche de l'accueil.
3. **Le lien Discord** dans `donnees/site.json` dès qu'il existe : le bouton apparaît partout sans toucher au code.
4. **Le spawn Brise-Voile réel en 3D** quand le build est fini (licence de la carte réglée), puis nouvelles affiches avec `outils/affiches/generer.js`.
5. **Données structurées** (JSON-LD `VideoGame` et `Organization`) pour un meilleur aperçu dans Google. Une heure de travail.
6. **Un journal de bord** (une page de nouvelles, alimentée par un fichier JSON) : la base de toute la communication, réutilisable sur Discord et les réseaux.
7. **Une image de partage par page** (le récit, voter, la boutique) au lieu d'une seule.
8. **Statut du serveur en direct** (joueurs connectés), seulement à l'ouverture et sans service tiers qui piste les visiteurs.
9. **Ménage de la V1** : retirer les fichiers inutilisés listés plus haut, avec l'accord du propriétaire.

## 5. Étape suivante : publier

À faire seulement avec le « oui » écrit du propriétaire :

1. Fusionner la PR 3 dans `main` (elle contient et remplace les PR 1 et 2, à fermer ensuite).
2. Ajouter le fichier `CNAME` avec `mc.nemelio.fr` sur `main`.
3. le propriétaire, dans Cloudflare (zone `nemelio.fr`) : un enregistrement `CNAME`, nom `mc`, cible `nemeliogit.github.io`, **nuage gris (DNS seulement)**. Ne toucher à rien d'autre : ni la racine `nemelio.fr`, ni MX, SPF, DKIM, DMARC.
4. le propriétaire, dans GitHub (`nemelio-siteMC`, Settings, Pages) : source `main`, domaine `mc.nemelio.fr`, puis cocher « Enforce HTTPS » quand GitHub l'autorise (quelques minutes à une heure).
5. Contrôle en ligne : les 10 pages, l'image de partage, le certificat.
