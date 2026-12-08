# Petits écrans et zoom de 200 %

**Ce qui change :** sous 901 × 560 px (tablette, zoom de 200 %), la page garde son défilement ordinaire ; l'impression ne change pas. Nouveau : une fenêtre ouverte défile seule, la page derrière ne bouge plus (à la molette comme au doigt) ; sur écran étroit, glisser sur le tableau ou le diagramme fait défiler la page.  
**Fichier à ouvrir :** `tests/fixtures/legende-nombreuses-ressources.json`.  
**Durée :** 10 minutes.

## Étapes

- [ ] 1. Sur un écran de 1280 × 720 ou moins, mettez le zoom du navigateur à 200 % (Ctrl + +). → Attendu : la page défile normalement, la légende est sous le Gantt, pas de défilement horizontal de la page.
- [ ] 2. Ouvrez **Colonnes ▾**. → Attendu : la liste s'insère sous le bouton sans sortir de la fenêtre.
- [ ] 3. Dans les outils du navigateur, passez en mode téléphone de 360 px de large. → Attendu : même chose ; la liste puis le Gantt sont l'un sous l'autre.
- [ ] 4. Passez en vue adaptative (Firefox : Ctrl + Maj + M) à 1024 × 768, simulation du toucher activée, et faites défiler la page de quelques lignes. → Attendu : la page défile.
- [ ] 5. Ouvrez **Réglages ⚙** et faites glisser le contenu de la fenêtre vers le haut jusqu'au bout, puis continuez. → Attendu : le contenu de la fenêtre défile ; la page derrière ne bouge pas, même une fois le bout atteint.
- [ ] 6. Faites glisser sur le titre de la fenêtre, puis sur le fond assombri autour. → Attendu : la page derrière ne bouge pas.
- [ ] 7. Appuyez sur Échap. → Attendu : la fenêtre se ferme ; la page est à la même position qu'à l'étape 4 et défile de nouveau au doigt.
- [ ] 8. Refaites les étapes 5 à 7 avec **Ressources** puis **Tableau de bord**, puis à 690 × 378. → Attendu : même comportement.
- [ ] 9. Toujours à 690 × 378, glissez verticalement au doigt sur le tableau, puis sur le diagramme ; puis glissez horizontalement sur chacun. → Attendu : le tableau et le diagramme sont l'un sous l'autre, chacun sur toute la largeur ; le glissé vertical fait défiler la page ; le glissé horizontal fait défiler le tableau ou le diagramme seul.
- [ ] 10. Quittez la vue adaptative, revenez à 100 %, puis cliquez **Imprimer le Gantt** (groupe Suivi). → Attendu : l'aperçu est le même qu'avant cette mise à jour.

En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur.

## Références

EF-155, EF-156, EF-159, EF-161 ; EX-04, EX-16 ; 4.4 ; décisions A.9 (lignes 1, 5, 9 et 10) ; journal C.1 du 8 décembre 2026. Branche `claude/ergonomie-ecran-979ec7`.
