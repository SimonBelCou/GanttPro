# WebKit 2 : une erreur masquée par Safari est tout de même signalée

**Ce qui change :** sous Safari, OpenPilojet ouvert depuis un fichier signale aussi les erreurs inattendues que le navigateur cache.
**Fichier à ouvrir :** aucun (le projet d'exemple suffit).
**Durée :** 5 minutes.

Sans Mac : dans un terminal, à la racine du dépôt, lancez `python tools/recette_webkit.py --erreur`. Une fenêtre WebKit s'ouvre et provoque une erreur d'essai après 5 secondes (message fictif « Camille Exemple »). Ce WebKit n'est pas Safari.

- [ ] 1. Lancez la commande ci-dessus et attendez 5 secondes. → Attendu : en haut de l'écran, le bandeau « Erreur inattendue (réf. xxxxxxxx-hhmmss). Exportez votre projet. », sans « Camille » ni texte technique.
- [ ] 2. Cliquez la croix du bandeau. → Attendu : le bandeau disparaît.
- [ ] 3. Ouvrez Réglages ⚙. → Attendu : « 1 ligne dans le journal. »
- [ ] 4. Cliquez « Voir le journal ». → Attendu : une ligne `app.unexpected`, niveau ERROR ; ni « Camille » ni « Script error ».

En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur.

## Références

EF-152, RG-60, RG-63 (`Specs_fonctionnelles.md`) ; annexe C.1, 8 décembre 2026.
