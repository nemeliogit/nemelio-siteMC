# Sites de vote retenus (préparés le 11/12/2026)

Choisis pour : audience francophone ou internationale forte, Votifier pris en charge, vote gratuit, pas de vote payant ni de « boost » acheté imposé. **Rien n'est inscrit** : l'inscription demande l'adresse publique du serveur, qui n'existe pas encore (bêta par tunnel playit, port Votifier 8192 fermé, DEC-50).

| Site | Public | Votifier | Délai entre deux votes | Pseudo dans l'adresse | Vérifié |
|---|---|---|---|---|---|
| serveur-prive.net | France, le plus visité | v1 (clé publique) ou v2 (jeton) | **à vérifier** à l'inscription (souvent court, ~1 h 30) | non connu | inscription à faire |
| top-serveurs.net (Top-Games) | France | jeton (v2), port 8192 par défaut, bouton « Test » | **à vérifier** | non connu | [doc Top-Games](https://top-games.net/integrations/nuvotifier-minecraft) |
| serveurs-minecraft.org | France, ancien | v1 | **à vérifier** | non connu | inscription à faire |
| minecraft-mp.com | international | Votifier (tutoriel sur le site) | 1 par jour | oui, `?username=` | [aide du site](https://minecraft-mp.com/help/) |
| minecraftservers.org | international | v1 et v2 (NuVotifier) | 1 par jour, remise à minuit UTC | oui, `?username=` | [aide du site](https://minecraftservers.org/help) |

Notre plugin ne compte qu'**un vote par site et par 20 h** (`delai-heures: 20`), même si un site permet de voter plus souvent : c'est voulu (récompenses lissées). Le compte à rebours du site web, lui, suit le délai du site (`delai_heures` dans `donnees/vote.json`) ; le mettre à jour après l'inscription.

## Ce que chaque site demande (préparer avant le jour J)

- **Adresse** : `play.nemelio.fr` ; **port de jeu** : 25565 (le jour J, avec la vraie adresse).
- **Votifier** : hôte `play.nemelio.fr`, port `8192`, puis au choix :
  - v1 : la **clé publique** du fichier `server/plugins/NemelioVote/` sur l'AM16 (fichier de clé publique créé au premier démarrage) ;
  - v2 : un **jeton** de `votifier.jetons` dans `config.yml` (un par site de préférence).
- **Version** : Java 26.3 ; **catégorie** : Skyblock ; **pays/langue** : France, français.
- **Bannière** : `docs/vote/banniere-468x60.png` (468 × 60, le format le plus demandé) ou `banniere-728x90.png`.
- **Textes** : ci-dessous.

## Textes prêts à coller

**Nom** : Nemelio · Skyblock aux donjons uniques

**Description courte (150 caractères)** : Skyblock français : donjons en labyrinthe qui changent chaque jour, compagnons à collectionner, 7 métiers, 2 camps. Ton île t'attend.

**Description longue** :

> L'Élio, le navire volant, s'est écrasé sur Brise-Voile. Rebâtis ton île avec ce que tu as sauvé !
>
> - **Les Profondeurs** : des donjons en labyrinthe, réassemblés chaque jour, avec un bestiaire et des boss maison.
> - **Compagnons à collectionner** : capture au filet, fusion, raretés.
> - **7 métiers** et leurs maîtres animés en 3D, **deux camps** (l'Équipage et les Ronciers), titres de prestige.
> - **Générateur à 6 niveaux**, îles de départ au choix, hôtel des ventes, boutiques de joueurs.
> - Menus peints et pack de ressources maison, sans mod à installer.
> - Communauté francophone, 13 ans et plus. Boutique 100 % cosmétique et confort : rien qui fasse gagner.
>
> Site : https://mc.nemelio.fr · Vote = clés de caisses + pièces, même hors ligne.

**Mots-clés** : skyblock, donjons, compagnons, métiers, français, survie, économie, 26.3, sans mod, communauté
