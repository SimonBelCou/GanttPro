# Changer de langue ne déplace pas les boutons

**Ce qui change :** à largeur de fenêtre égale, passer du français à l'anglais (et inversement) laisse chaque bouton des barres du haut et de la barre « Affichage » exactement à sa place.  
**Fichier à ouvrir :** `tests/fixtures/legende-nombreuses-ressources.json` (données fictives), navigateur en plein écran (fenêtre d'environ 1900 px), zoom du navigateur à 100 %.  
**Durée :** 6 minutes.

## Étapes

- [ ] 1. Ouvrez le fichier avec **Fichier ▾ → Importer**, en français. → Attendu : les barres s'affichent ; repérez sur quelle ligne se trouvent « Charge des ressources » et « Plein écran du Gantt ».
- [ ] 2. Faites une capture d'écran des barres (touche Impr. écran). → Attendu : la capture est prise.
- [ ] 3. Cliquez sur **English**. → Attendu : les libellés passent en anglais ; aucun bouton ne change de ligne ni de place (« Resource load » est là où était « Charge des ressources », « Full-screen Gantt » là où était « Plein écran du Gantt »).
- [ ] 4. Comparez avec la capture de l'étape 2. → Attendu : mêmes positions ; certains boutons anglais ont simplement un peu d'espace autour de leur texte.
- [ ] 5. Cliquez sur **Français**. → Attendu : retour aux libellés français, toujours aux mêmes places.
- [ ] 6. Réduisez la fenêtre à environ la moitié de l'écran, puis refaites les étapes 3 et 5. → Attendu : les barres passent sur plus de lignes, mais de la même façon dans les deux langues.
- [ ] 7. Remettez la fenêtre en grand et zoomez à 400 % (Ctrl et + plusieurs fois). → Attendu : la page passe en affichage étroit, sans défilement horizontal ; aucun bouton n'est coupé.
- [ ] 8. Toujours à 400 %, allez sur **English** avec Tab et appuyez sur Entrée, puis de nouveau sur Entrée. → Attendu : la langue change deux fois ; le contour de focus reste visible sur le bouton (« Français », puis « English »).
- [ ] 9. Revenez à 100 % (Ctrl et 0). → Attendu : retour à l'affichage de l'étape 1.

En cas d'écart : notez le numéro de l'étape, la largeur de la fenêtre, la langue et le bouton qui a bougé ; joignez si possible les deux captures.

## Références

EF-158, EF-156 ; décision A.9 (ligne 8) et journal C.1 du 8 décembre 2026 ; écart noté sur la fiche `ecran-listes-fichier-et-colonnes.md`. Branche `claude/ergonomie-ecran-979ec7`.
