# Fenêtres 2 — Lire au clavier un long message qui déborde

**Ce qui change** : quand le texte d'une fenêtre est trop long pour l'écran (fort zoom, petit écran), on peut le
rejoindre avec Tab et le faire défiler au clavier, même s'il ne contient aucun bouton.
**Fichier à ouvrir** : `tests/fixtures/refus-boucle-longue.json`, par « Fichier ▾ », puis « Importer » (il est refusé : c'est voulu).
**Durée** : 6 minutes

- [ ] 1. Ouvrez OpenPilojet, puis zoomez le navigateur à 400 % (Ctrl + « + » plusieurs fois). → Attendu : la page s'affiche en très grand.
- [ ] 2. Importez `refus-boucle-longue.json`. → Attendu : une fenêtre de refus s'ouvre ; elle parle d'une « Boucle de dépendances » suivie d'une longue suite « T… → T… », et son texte est coupé par une barre de défilement ; le focus est sur le bouton **Valider**.
- [ ] 3. Appuyez sur **Maj + Tab**. → Attendu : le focus passe sur le texte du message (contour de focus visible autour du texte).
- [ ] 4. Appuyez plusieurs fois sur **Flèche bas**, puis sur **Fin**. → Attendu : le texte défile jusqu'à la fin de la suite ; le titre et la croix restent en haut, **Valider** reste en bas.
- [ ] 5. Avec un lecteur d'écran (NVDA ou VoiceOver), refaites l'étape 3. → Attendu : il annonce une région portant le titre de la fenêtre, puis lit le texte.
- [ ] 6. Appuyez sur **Tab**. → Attendu : le focus revient sur **Valider**.
- [ ] 7. Appuyez sur **Échap**, revenez au zoom 100 % (Ctrl + 0), puis importez de nouveau le même fichier. → Attendu : la même fenêtre s'ouvre, sans barre de défilement si tout le texte tient ; **Maj + Tab** depuis **Valider** va alors directement à la croix « × », sans s'arrêter sur le texte.
- [ ] 8. Appuyez sur **Échap**. → Attendu : la fenêtre se ferme ; le projet ouvert n'a pas changé.

À faire sous Chrome (ou Edge) et sous Firefox ; si possible aussi sous Safari, où le défaut était le plus visible.
En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur.

## Références

EF-160, EX-01, EX-04 ; Specs_fonctionnelles.md annexe C.1 (8 décembre 2026). RGAA 12.13, WCAG 2.1.1.
