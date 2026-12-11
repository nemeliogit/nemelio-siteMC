# Votes en direct sur la page Voter : proposition (non activée)

**Ce qui est possible gratuitement, sans ouvrir le serveur et sans secret dans le dépôt** : une action GitHub planifiée (gratuite pour un dépôt public) qui, toutes les heures, lit les API des sites de vote avec leurs clés rangées dans les **secrets GitHub Actions** du dépôt, et publie `donnees/stats-vote.json` (votes du mois, 5 meilleurs voteurs, jauge de vote party).

**Limites** :
- Ne compte que les sites qui ont une API (minecraft-mp.com en a une, avec clé ; les autres à vérifier à l'inscription).
- La jauge de vote party exacte est dans le serveur, pas sur les sites : il faudrait que le serveur publie son compteur. Ça demande un jeton GitHub sur l'AM16 (secret sur la machine, jamais dans le dépôt) : à décider avec le propriétaire.
- Retard d'une heure au plus. Afficher des pseudos de joueurs sur le site est une donnée personnelle : à mentionner dans la page Confidentialité avant d'activer.

**Activation** : `"statistiques": true` dans `donnees/vote.json` dès que le fichier existe. Sans lui, la section reste cachée.
