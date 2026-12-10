# Fiche : l'en-tête du rapport d'état se lit bien

- **Ce qui change** : dans le rapport d'état, le titre du projet ne chevauche plus la ligne « Voyant » et la note sous « Inclure les montants » n'est plus écrasée en colonne.
- **Fichier à ouvrir** : `tests/fixtures/projet-atlas-budget.json`
- **Durée** : 3 minutes

- [ ] 1. Ouvrez `OpenPilojet.html`, importez `projet-atlas-budget.json`, puis cliquez sur **Rapport d'état**. → Attendu : le titre « Atlas – application de réservation (budget) » tient sur une ligne, à côté du voyant ; les lignes « Rapport du… » et « Voyant : … » sont en dessous.
- [ ] 2. Regardez à gauche, sous la case « Inclure les montants ». → Attendu : la note « Décochée à chaque ouverture… » s'écrit sur toute la largeur de la colonne, en quelques lignes.
- [ ] 3. Réduisez la fenêtre du navigateur de moitié en largeur. → Attendu : le titre passe à la ligne si besoin, sans chevaucher un autre texte.

En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur.

## Références

EF-88 (Specs_fonctionnelles.md).
