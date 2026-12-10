# Fiche : le numéro de version est visible partout

- **Ce qui change** : le numéro de version d'OpenPilojet (1.0.1) apparaît dans l'onglet du navigateur, l'aide, le rapport et les fichiers enregistrés.
- **Fichier à ouvrir** : `tests/fixtures/projet-exemple.json`
- **Durée** : 5 minutes

- [ ] 1. Ouvrez `OpenPilojet.html` et regardez le titre de l'onglet du navigateur. → Attendu : « OpenPilojet 1.0.1 ».
- [ ] 2. Cliquez sur « ? » (aide). → Attendu : la fenêtre indique « version 1.0.1 ».
- [ ] 3. Fermez l'aide, importez `projet-exemple.json` et cliquez sur **Rapport d'état**. → Attendu : sous le dernier bloc, la ligne « Rapport établi avec OpenPilojet 1.0.1. ».
- [ ] 4. Cliquez sur **Copier le texte**, puis collez dans un éditeur de texte. → Attendu : la dernière ligne est « Rapport établi avec OpenPilojet 1.0.1. ».
- [ ] 5. Fermez le rapport, cliquez sur **Fichier ▾**, puis **Exporter**, gardez « Projet OpenPilojet », cliquez sur **Exporter** et ouvrez le fichier dans un éditeur de texte. → Attendu : en tête du fichier, `"format": 4` puis `"app": "1.0.1"`.

En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur.

## Références

EF-153, R-106 (Specs_fonctionnelles.md).
