# Régler la hauteur de la légende

**Ce qui change :** une barre horizontale entre la liste + Gantt et la légende se tire à la souris ou se règle au clavier ; double-clic pour revenir à la hauteur automatique.  
**Fichier à ouvrir :** `tests/fixtures/legende-nombreuses-ressources.json` (30 personnes et 12 catégories fictives), dans une fenêtre d'au moins 1280 × 720, zoom du navigateur à 100 %.  
**Durée :** 8 minutes.

## Étapes

- [ ] 1. Ouvrez le fichier avec **Fichier ▾ → Importer**. → Attendu : une barre grise horizontale, avec une petite poignée au milieu, sépare le Gantt de la légende ; la légende est en bas de la fenêtre.
- [ ] 2. Survolez la barre, puis tirez-la vers le bas. → Attendu : le curseur devient une double flèche verticale ; le Gantt grandit, la légende rapetisse et défile dans sa zone.
- [ ] 3. Tirez la barre tout en bas. → Attendu : la légende garde au moins une ligne visible ; la page ne défile pas.
- [ ] 4. Tirez la barre tout en haut. → Attendu : la légende s'agrandit jusqu'à laisser environ 200 px à la liste et au Gantt (quelques lignes de tâches), pas plus.
- [ ] 5. Double-cliquez sur la barre. → Attendu : la légende revient à sa hauteur automatique.
- [ ] 6. Appuyez sur Tab jusqu'à la barre. → Attendu : un contour de focus la rend visible.
- [ ] 7. Appuyez sur flèche haut, puis Maj + flèche bas, puis Début. → Attendu : la légende grandit un peu, rapetisse davantage, puis revient à la hauteur automatique.
- [ ] 8. Réglez une petite légende, puis cliquez sur **Plein écran du Gantt**. → Attendu : pas de barre ; la légende est entière et repliable par son titre (comme avant).
- [ ] 9. Appuyez sur Échap. → Attendu : la barre revient et la légende retrouve la hauteur réglée à l'étape 8.
- [ ] 10. Rechargez la page (F5). → Attendu : la hauteur automatique est revenue (le réglage n'est pas enregistré).

En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur.

## Références

EF-153, EF-151, EF-108 ; décision A.9 (ligne 6, E7) et journal C.1 du 7 décembre 2026. Branche `claude/ergonomie-ecran-979ec7`.
