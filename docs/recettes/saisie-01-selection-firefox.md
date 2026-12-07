# Saisie 1 — Le clic garde la sélection sous Firefox

**Ce qui change** : sous Firefox, cliquer dans un champ de texte sélectionne tout son texte ; la première lettre tapée le remplace (comme sous Chrome et Edge).
**Fichier à ouvrir** : `tests/fixtures/projet-atlas-budget.json`, **dans Firefox**.
**Durée** : 2 minutes

- [ ] 1. Cliquez sur la tâche « Cadrage » dans la liste pour ouvrir sa fiche, puis cliquez au milieu du champ « Nom ». → Attendu : tout le texte « Cadrage » est surligné.
- [ ] 2. Tapez la lettre Z. → Attendu : le champ contient seulement « Z ».
- [ ] 3. Tapez « abc », puis cliquez entre le « a » et le « b ». → Attendu : le curseur se place à l'endroit cliqué, rien n'est surligné (seul le premier clic sélectionne tout). Fermez ensuite la fiche sans enregistrer.

Validé par : ______________________  Date : ____ / ____ / ________

En cas d'écart : notez le numéro de l'étape, ce que vous voyez et la version de Firefox.

## Références

Sélection du texte à la saisie (remarques de recette G1 à G6) ; contrôles « saisie » de `tests/test_v3_budget.py`. Mode d'emploi : `docs/recettes/README.md`.
