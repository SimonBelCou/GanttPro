# Repérer la légende

**Ce qui change :** le titre « Légende » s'affiche aussi dans la vue normale, en tête de la légende, en bas de la fenêtre.  
**Fichier à ouvrir :** `tests/fixtures/legende-nombreuses-ressources.json` (personnes et catégories fictives), fenêtre d'au moins 1280 × 720, zoom du navigateur à 100 %.  
**Durée :** 3 minutes.

## Étapes

- [ ] 1. Ouvrez le fichier avec **Fichier ▾ → Importer**. → Attendu : en bas de la fenêtre, sous la barre grise, la légende commence par le mot **Légende** en gras.
- [ ] 2. Cliquez sur le mot **Légende**. → Attendu : rien ne se passe ; la légende reste dépliée (ce n'est pas un bouton dans la vue normale).
- [ ] 3. Cliquez sur **Plein écran du Gantt**. → Attendu : le titre devient le bouton **▾ Légende**.
- [ ] 4. Cliquez sur **▾ Légende**. → Attendu : la légende se replie, le bouton affiche **▸ Légende**.
- [ ] 5. Appuyez sur Échap. → Attendu : retour à la vue normale ; la légende est dépliée et son titre **Légende** est toujours affiché.
- [ ] 6. Cliquez sur le bouton **English** de la barre du projet. → Attendu : le titre devient **Legend**.

En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur. Dites aussi si le titre seul suffit à repérer la légende ou si vous préférez un titre repliable dans la vue normale (arbitrage A.9, ligne 7).

## Références

EF-155, EF-157 ; décision A.9 (ligne 7) et journal C.1 du 8 décembre 2026 ; remarque de recette notée dans `docs/reprise-budget.md`. Branche `claude/ergonomie-ecran-979ec7`.
