# WebKit 1 — Le premier clic compte après une saisie (Safari)

**Ce qui change** : sous Safari, le premier clic sur un bouton de la barre d'outils, juste après avoir modifié la date « Début projet », n'était pas pris en compte. Il l'est maintenant.
**Fichier à ouvrir** : `tests/fixtures/projet-atlas-budget.json`, **dans Safari (Mac ou iPad)**.
**Sans Safari** : lancez `python tools/recette_webkit.py` depuis le dossier du dépôt. Une fenêtre WebKit (le moteur de Safari, version de test de Playwright) s'ouvre sur OpenPilojet. Elle n'a pas de sélecteur de fichiers : à l'étape 1, cliquez « Importer » et le script fournit lui-même le fichier d'essai. Notez « WebKit Playwright » dans « Validé par ». Dernier recours : votre navigateur habituel, qui vérifie seulement que rien n'a changé.
**Durée** : 5 minutes

- [ ] 1. Importez le fichier indiqué ci-dessus. → Attendu : « Début projet » affiche le 7 septembre 2026 et un bouton « Thème : clair » est visible. Si le bouton affiche un autre thème, cliquez-le jusqu'à « Thème : clair ».
- [ ] 2. Remplacez la date « Début projet » par le 14 septembre 2026, sans cliquer ailleurs. → Attendu : le champ affiche le 14 septembre 2026.
- [ ] 3. Cliquez une seule fois sur « Thème : clair ». → Attendu : le bouton affiche « Thème : sombre » et le fond devient sombre.
- [ ] 4. Remplacez la date « Début projet » par le 21 septembre 2026, sans cliquer ailleurs. → Attendu : le champ affiche le 21 septembre 2026.
- [ ] 5. Cliquez une seule fois sur « Liens : ON ». → Attendu : le bouton affiche « Liens : OFF » et les flèches entre les barres disparaissent.
- [ ] 6. Remplacez la date « Début projet » par le 28 septembre 2026, sans cliquer ailleurs. → Attendu : le champ affiche le 28 septembre 2026.
- [ ] 7. Cliquez une seule fois sur « Thème : sombre ». → Attendu : le bouton affiche « Thème : système ».
- [ ] 8. Remplacez la date « Début projet » par le 7 septembre 2026, sans cliquer ailleurs. → Attendu : le champ affiche le 7 septembre 2026.
- [ ] 9. Cliquez une seule fois sur « English ». → Attendu : l'interface passe en anglais et le bouton affiche « Français ».
- [ ] 10. Cliquez une seule fois sur « Français ». → Attendu : l'interface revient en français.

Validé par : ______________________  Date : ____ / ____ / ________

En cas d'écart : notez le numéro de l'étape, ce que vous voyez, l'appareil et la version de Safari.

**Limite connue, à ne pas compter comme écart** : un bouton placé sous les alertes (par exemple « Replier la liste ») peut encore ignorer le premier clic si la nouvelle date ajoute des lignes d'alertes, car le bouton se déplace pendant le clic.

## Références

EX-16 ; journal C du 4 novembre 2026 ; `PCA.md`, problèmes récurrents ; test `tests/test_v3_clic_change.py`. Mode d'emploi : `docs/recettes/README.md`.
