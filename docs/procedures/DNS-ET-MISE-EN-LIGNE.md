# Mettre le site en ligne sur mc.nemelio.fr (et play.nemelio.fr)

**But** : que `https://mc.nemelio.fr` affiche le site, et que `play.nemelio.fr` mène au serveur de jeu. **Temps** : 15 minutes de clics, puis jusqu'à 24 h d'attente (propagation et certificat HTTPS).

**À ne jamais toucher** : les enregistrements mail du domaine (`MX`, `TXT` qui contiennent `spf`, `_dmarc`, `*._domainkey`) et ceux de l'autre site (`nemelio.fr` lui-même, `www`, tout ce qui sert `/ret/`, `/atelier/`). On **ajoute** des enregistrements, on n'en modifie aucun.

Pourquoi un sous-domaine : `nemelio.fr` sert déjà ton autre site (Cloudflare Workers). Le pointer vers GitHub ferait disparaître la formation et l'atelier.

## Étape 1 · Claude (après ton « oui » écrit)

Fusion de la PR sur `main`, puis fichier `CNAME` contenant `mc.nemelio.fr`. GitHub sert alors le site, mais le nom ne marche qu'après l'étape 2.

## Étape 2 · Toi, chez Cloudflare (là où est gérée la zone nemelio.fr)

1. Va sur https://dash.cloudflare.com, clique sur **nemelio.fr**, puis **DNS** > **Enregistrements**.
2. Clique **Ajouter un enregistrement** :
   - Type : `CNAME`
   - Nom : `mc`
   - Cible : `nemeliogit.github.io`
   - Statut du proxy : **DNS uniquement (nuage gris)**. Important : avec le nuage orange, GitHub ne peut pas créer le certificat HTTPS.
   - Enregistre.
3. Résultat attendu : une ligne `CNAME mc nemeliogit.github.io DNS uniquement`.

## Étape 3 · Toi, chez GitHub : protéger le domaine

1. https://github.com/settings/pages (compte `nemeliogit`) > **Add a domain** > tape `nemelio.fr` > **Add domain**.
2. GitHub affiche un enregistrement `TXT` (nom du genre `_github-pages-challenge-nemeliogit`, valeur = une suite de lettres). Ajoute-le chez Cloudflare (type `TXT`, nom et valeur copiés tels quels).
3. Reviens sur GitHub, clique **Verify**. Cela empêche quelqu'un d'autre de brancher un site sur un de tes sous-domaines.

## Étape 4 · Toi, chez GitHub : réglages du dépôt

1. https://github.com/nemeliogit/nemelio-siteMC/settings/pages
2. **Custom domain** doit afficher `mc.nemelio.fr` (sinon tape-le, **Save**). Attends le message vert « DNS check successful ».
3. Coche **Enforce HTTPS** dès que la case n'est plus grisée (de quelques minutes à 24 h).

## Vérifier

- https://mc.nemelio.fr s'ouvre avec le cadenas, sur ordinateur et sur téléphone.
- http://mc.nemelio.fr (sans s) renvoie vers https.
- https://nemelio.fr affiche toujours ton autre site, et tes mails arrivent toujours.

## Si ça ne marche pas

- « DNS check unsuccessful » : attendre 1 h ; vérifier le nuage **gris** et la cible exacte `nemeliogit.github.io` (sans nom de dépôt).
- Erreur de certificat : décocher puis recocher le domaine dans l'étape 4, attendre.
- Écris-moi la capture d'écran : je te dis quoi corriger.

---

# play.nemelio.fr vers le tunnel playit (bêta)

**But** : les testeurs tapent `play.nemelio.fr` au lieu de l'adresse playit. Le jour de la vraie adresse, on change seulement ces deux lignes.

Il faut le **port public** du tunnel : tableau de bord https://playit.gg > ton tunnel Minecraft > adresse `lr-traveller.tun.ply.gg:<PORT>`.

Chez Cloudflare (DNS > Ajouter), deux enregistrements :

1. Type `CNAME`, nom `play`, cible `lr-traveller.tun.ply.gg`, **DNS uniquement (gris)**.
2. Type `SRV`, nom `_minecraft._tcp.play`, priorité `0`, poids `5`, port `<PORT>`, cible `lr-traveller.tun.ply.gg`.

Vérifier : dans Minecraft, Multijoueur > Ajouter un serveur > `play.nemelio.fr` : le serveur doit apparaître. Si non, attendre 30 min et relancer Minecraft.

Le jour J (vraie adresse) : supprimer ces deux lignes (avec ton accord) et mettre un enregistrement `A` `play` vers la vraie adresse IP, port 25565 par défaut. Les sites de vote, qui utilisent aussi `play.nemelio.fr` pour Votifier (port 8192), suivront sans rien changer chez eux.
