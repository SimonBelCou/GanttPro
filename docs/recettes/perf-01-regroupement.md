# Performances 1 — Regroupement plus rapide, affichage inchangé

**Ce qui change** : regrouper un gros projet (1 000 tâches) est plus rapide. L'affichage de la liste et du Gantt doit
rester exactement le même qu'avant.
**Fichiers à ouvrir** : `tests/fixtures/projet-exemple.json`, puis `tests/fixtures/projet-1000-taches.json`, par « Fichier ▾ », puis « Importer ».
**Durée** : 7 minutes

- [ ] 1. Importez `projet-exemple.json`. Dans la barre de vue, choisissez **Grouper par** → **Catégorie**. → Attendu : un en-tête par catégorie, les tâches rangées dessous, le message « Vue regroupée : la hiérarchie est suspendue. »
- [ ] 2. Comparez une ligne de la liste avec sa barre dans le Gantt (nom, dates, avancement, couleur). → Attendu : rien n'a changé par rapport à la version précédente ; la barre est à la hauteur de sa ligne.
- [ ] 3. Choisissez **Grouper par** → **Ressource**. → Attendu : un en-tête par ressource ; les absences d'une ressource sont hachurées sur son en-tête dans le Gantt.
- [ ] 4. Cliquez une tâche dans un groupe : sa fiche s'ouvre. Changez sa durée et validez. → Attendu : la ligne et la barre se mettent à jour, le regroupement reste affiché.
- [ ] 5. Choisissez **Grouper par** → **Aucun**. → Attendu : la hiérarchie revient comme au départ.
- [ ] 6. Importez `projet-1000-taches.json`, puis choisissez **Grouper par** → **Catégorie**, puis **Statut**, puis **Aucun**. → Attendu : chaque changement s'affiche sans attente perceptible (moins d'une seconde, même sur un poste ancien).
- [ ] 7. Faites défiler la liste jusqu'en bas avec le regroupement **Statut**. → Attendu : la liste et le Gantt défilent ensemble, sans ligne décalée ni vide.

En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur.

## Références

Décision X1 du 3 novembre 2026 (EX-25 : regrouper 1 000 tâches en moins de 100 ms). RG-27,
Specs_fonctionnelles.md annexe C.1. Mesures avant / après dans `CHANGELOG.md`.
