# Fenêtres 1 — Annuler dans une fenêtre, croix toujours en haut

**Ce qui change** : Ctrl + Z et Ctrl + Y marchent sans fermer les fenêtres qui modifient le projet ; seul le corps d'une
fenêtre défile, le titre et la croix restent en haut à droite.
**Fichier à ouvrir** : `tests/fixtures/taux-profils-base.json`, par « Fichier ▾ », puis « Importer ».
**Durée** : 6 minutes

- [ ] 1. Cliquez **Ressources**. Dans la ligne d'Alice, choisissez « Aucun profil » dans la liste **Profil de coût**. → Attendu : Alice est « sans taux » ; le focus reste sur la liste.
- [ ] 2. Appuyez sur **Ctrl + Z**. → Attendu : Alice retrouve le profil « Analyste » (400,00 €) ; la fenêtre reste ouverte et le focus reste sur la même liste.
- [ ] 3. Appuyez sur **Ctrl + Y**. → Attendu : Alice redevient « sans taux ».
- [ ] 4. Cliquez dans le champ **Nom** de Bob, tapez une lettre, puis appuyez sur **Ctrl + Z**. → Attendu : seule la lettre tapée disparaît (annulation de la frappe) ; rien d'autre ne change.
- [ ] 5. Cliquez **Supprimer Bob**, puis appuyez sur **Ctrl + Z** pendant que la confirmation est affichée, et choisissez **Annuler** dans la confirmation. → Attendu : rien ne change ; Alice est toujours « sans taux ».
- [ ] 6. Réduisez la fenêtre du navigateur (environ 800 × 400 pixels). → Attendu : le corps de la fenêtre Ressources a des barres de défilement.
- [ ] 7. Faites défiler le corps vers le bas, puis vers la droite. → Attendu : le titre « Ressources » et la croix « × » restent en haut à droite ; les boutons du bas restent visibles.
- [ ] 8. Remettez le navigateur à sa taille, puis fermez la fenêtre (Échap). → Attendu : le focus revient sur le bouton **Ressources**.

En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur.

## Références

Demandes de recette du 7 décembre 2026 (fiches Taux 2 et 4), PR #14. EF-55, Specs_fonctionnelles.md annexe C.1.
