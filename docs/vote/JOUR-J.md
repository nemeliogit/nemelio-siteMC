# Jour J du vote : checklist (une page)

À faire le jour où le serveur a sa vraie adresse publique. Chaque geste qui touche le serveur demande l'accord écrit du propriétaire.

1. **DNS** (le propriétaire, 5 min) : `play.nemelio.fr` pointe vers la vraie adresse (enregistrement `A`, voir `docs/procedures/DNS-ET-MISE-EN-LIGNE.md`, fin). Vérifier en jeu.
2. **Port 8192** (le propriétaire, sur l'AM16 ou la box, droits d'administrateur) : ouvrir le port TCP 8192 entrant vers le serveur. Rien d'autre (jamais RCON 25575/25576 ni le build 25566).
3. **Inscriptions** (le propriétaire, 10 min par site) : sur chaque site de `docs/vote/SITES-DE-VOTE.md`, ajouter le serveur avec les textes et la bannière prêts. Champs Votifier : hôte `play.nemelio.fr`, port `8192`, clé publique (fichier dans `server\plugins\NemelioVote\` sur l'AM16) ou jeton (`votifier.jetons` du `config.yml`, sur l'AM16 seulement : c'est un secret).
4. **Adresses de vote** (Claude) : recopier l'adresse de vote de chaque site dans `donnees/vote.json` du site (et passer `"actif": true`), et dans `sites-vote.yml`.
5. **Serveur** (session serveur, accord du propriétaire) : poser `sites-vote.yml` dans `E:\nemelio-skyblock\dl\`, lancer `scripts/deploiement/2026-12-12-sites-vote.ps1 -Site "https://mc.nemelio.fr"` (dépôt nemelio-skyblock). Il remplit `sites:` et `liens.vote`.
6. **Test** : bouton « test vote » de chaque site, avec ton pseudo.
7. **Contrôle** : dans `server\logs\latest.log`, la ligne `Vote de <pseudo> : COMPTE` pour chaque site ; en jeu, `/vote` montre la récompense à récolter.
8. **Délais** : relever le vrai délai de chaque site et le mettre dans `delai_heures` de `donnees/vote.json`.
