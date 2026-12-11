# Moyens de paiement : comparatif (11/12/2026)

**État** : le propriétaire n'a pas de statut pour vendre et ne vend rien pour l'instant. La boutique est un **aperçu** (`"mode": "apercu"`). Rien n'est ouvert chez aucun prestataire.

| | Tebex | Stripe | Mollie | PayPal |
|---|---|---|---|---|
| Qui est le vendeur légal | **Tebex** (revendeur, « merchant of record ») | Toi | Toi | Toi |
| TVA, factures, litiges, fraude | gérés par Tebex | à ta charge | à ta charge | à ta charge |
| Livraison en jeu | plugin Tebex ou petit plugin maison | à coder (plugin qui lit l'API Stripe depuis le serveur) | à coder | à coder |
| Coût (à revérifier à l'ouverture) | ~5 % + frais de carte, sans abonnement | ~1,5 % + 0,25 € (cartes européennes) | ~1,8 % + 0,25 € | ~2,9 % + 0,35 € |
| Ce qu'il faut | statut, identité, IBAN | statut, IBAN, identité | idem | idem |
| Mineurs | parcours prévu pour les jeux | à gérer | à gérer | compte PayPal réservé aux majeurs |

Sources : [comparatif PayNow/Tebex](https://paynow.gg/compare/tebex) (tiers, à recouper), [frais Tebex](https://docs.tebex.io/creators/tebex-checkout/fees), [API Headless de Tebex](https://docs.tebex.io/developers/headless-api/overview). Lostgard (modèle cité par le propriétaire) propose les quatre.

**Recommandation** : Tebex à l'ouverture (rien à coder côté web, aucune obligation de TVA pour le propriétaire, le site est déjà prêt pour son API Headless avec le seul jeton public). Stripe en complément plus tard, si le volume rend les 5 % coûteux.

**Ce que le site sait déjà faire** (`assets/js/boutique.js`) : en mode `test` ou `reel`, création du panier Tebex avec le pseudo, ajout de l'article, renvoi vers le paiement Tebex, retour sur `/boutique/merci/`. **Non testé** : il faut un compte Tebex en bac à sable.

**Plugin Tebex sur Paper 26.3** : non vérifié. Sinon, un petit plugin maison qui lit les commandes à livrer (lot séparé).
