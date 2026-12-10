# Recettes par fiches

Une fiche = un petit paquet à valider (10 étapes et 15 minutes au plus). Une fiche par fichier ci-dessous.

| Fiche | Ce qu'elle valide | Pull request | Durée | Statut |
|---|---|---|---|---|
| [taux-01-sans-taux.md](taux-01-sans-taux.md) | Tant qu'aucun profil de coût n'existe, l'application se comporte comme avant | #14 | 5 minutes | faite le 7 décembre 2026 (2 écarts corrigés puis revérifiés : « null » dans la fiche d'une ressource sans tâche, titre « SPI » sur la graduation 2,0) |
| [taux-02-profils.md](taux-02-profils.md) | Vous pouvez créer et nommer des profils de coût (un profil regroupe des lignes de taux par jour, partagées par les ressources qui l'utilisent) | #14 | 5 minutes | faite le 7 décembre 2026 (1 écart corrigé puis revérifié : fenêtre Ressources trop étroite, la croix défilait avec le contenu) |
| [taux-03-lignes-de-taux.md](taux-03-lignes-de-taux.md) | Vous pouvez ajouter une ligne de taux à un profil ; les valeurs incorrectes sont refusées avec une explication | #14 | 5 minutes | faite le 7 décembre 2026 |
| [taux-04-dates-des-lignes.md](taux-04-dates-des-lignes.md) | Un taux peut changer à une date donnée ; les lignes se classent par date, sans deux lignes le même jour | #14 | 7 minutes | faite le 7 décembre 2026 (étape 6 : Annuler n'était pas accessible dans la fenêtre ; Ctrl + Z y marche désormais, voir la fiche Fenêtres 1) |
| [taux-05-cout-fiches-taches.md](taux-05-cout-fiches-taches.md) | La fiche d'une tâche affiche son coût calculé à partir des taux de ses ressources | #14 | 5 minutes | faite le 7 décembre 2026 |
| [taux-06-cout-fiche-ressource.md](taux-06-cout-fiche-ressource.md) | La fiche d'une ressource affiche son coût, accepte un taux nominatif et arrondit au centime une seule fois | #14 | 12 minutes | faite le 7 décembre 2026 (étape 7 précisée : durée de la tâche à 1) |
| [taux-07-budget-cout-ressources.md](taux-07-budget-cout-ressources.md) | Le tableau de bord compare le coût calculé des ressources au budget saisi, sans jamais modifier ce dernier (le budget saisi reste la référence du BAC, de la valeur acquise et des baselines) | #14 | 8 minutes | faite le 7 décembre 2026 (écart corrigé : fenêtre et graphique étirés à tout l'écran sur grand écran ; à revérifier d'un coup d'œil) |
| [taux-08-revision-taux.md](taux-08-revision-taux.md) | Un taux qui change à une date donnée est appliqué jour par jour, et un taux nominatif (prestataire) remplace celui du profil | #14 | 6 minutes | faite le 7 décembre 2026 (étape 7 : coût partiel désormais marqué sur la ligne de la ressource) |
| [taux-09-sans-taux-signale.md](taux-09-sans-taux-signale.md) | Une ressource sans taux n'est jamais valorisée en silence : elle est signalée « sans taux » et le total est annoncé partiel | #14 | 7 minutes | faite le 7 décembre 2026 |
| [taux-10-masquer-export-json.md](taux-10-masquer-export-json.md) | Les montants peuvent être masqués, et l'export JSON n'emporte les taux que si vous le demandez | #14 | 12 minutes | faite le 7 décembre 2026 (écart corrigé : graphiques du tableau de bord trop petits) |
| [taux-11-export-tableur.md](taux-11-export-tableur.md) | Les exports Excel et CSV portent le coût des ressources seulement si vous incluez les montants ; MS Project n'en reçoit jamais | #14 | 12 minutes | faite le 7 décembre 2026 |
| [taux-12-fichiers-refuses.md](taux-12-fichiers-refuses.md) | Un fichier dont les profils ou taux sont invalides est refusé en entier, sans toucher au projet ouvert | #14 | 5 minutes | faite le 7 décembre 2026 |
| [taux-13-supprimer-profil.md](taux-13-supprimer-profil.md) | Supprimer un profil demande confirmation et peut être annulé, profil des ressources compris | #14 | 5 minutes | faite le 7 décembre 2026 (étape 5 : focus corrigé sous Firefox, revérifié) |
| [taux-14-clavier.md](taux-14-clavier.md) | Les profils et les taux s'utilisent au clavier, avec des champs nommés pour un lecteur d'écran, y compris en thème sombre | #14 | 10 minutes | faite le 7 décembre 2026 |
| [taux-15-controle-final.md](taux-15-controle-final.md) | Dernière vérification avant de valider la mise à jour de l'étape C | #14 | 3 minutes | faite le 7 décembre 2026 |
| [saisie-01-selection-firefox.md](saisie-01-selection-firefox.md) | Sous Firefox, cliquer dans un champ sélectionne tout son texte ; la première lettre tapée le remplace | #29 | 2 minutes | faite le 7 décembre 2026 |
| [fenetres-01-annuler-et-croix.md](fenetres-01-annuler-et-croix.md) | Ctrl + Z marche sans fermer une fenêtre ; la croix reste en haut à droite quel que soit le défilement | #14 | 6 minutes | faite le 7 décembre 2026 |
| [taux-profils-accessibilite.md](taux-profils-accessibilite.md) | Titres des profils de coût, étiquette visible des taux, erreur de la fenêtre Ressources lue | #26 | 10 min | faite le 7 décembre 2026 |
| [taux-fiche-ressource-sans-taux.md](taux-fiche-ressource-sans-taux.md) | « sans taux » au lieu de 0,00 € dans la fiche d'une ressource, coût partiel, export inchangé | #26 | 8 min | faite le 7 décembre 2026 |
| [taux-export-anonyme-profils.md](taux-export-anonyme-profils.md) | Profils renommés « Profil 1… » dans un export sans noms de personnes, aide sous le nom du profil | #26 | 12 min | faite le 7 décembre 2026 |
| [montants-masques-texte.md](montants-masques-texte.md) | Montants masqués affichés en texte « •••• » lu « montant masqué » | #26 | 10 min | faite le 7 décembre 2026 (1 écart corrigé : bouton enfoncé visible) |
| [perf-01-regroupement.md](perf-01-regroupement.md) | Regrouper 1 000 tâches est plus rapide ; la liste et le Gantt s'affichent exactement comme avant | #28 | 7 minutes | faite le 7 décembre 2026 |
| [courbes-pv-ev-ac.md](courbes-pv-ev-ac.md) | Courbes PV / EV / AC de l'onglet Budget (EF-151) | #30 | 10 minutes | faite le 8 décembre 2026 |
| [rapport-valeur-acquise-points-seuls.md](rapport-valeur-acquise-points-seuls.md) | Bloc « Valeur acquise » du rapport avec des points de situation seuls (X2) | #30 | 5 minutes | faite le 8 décembre 2026 |
| [journal-refus-et-erreur-inattendue.md](journal-refus-et-erreur-inattendue.md) | Un fichier refusé et une erreur inattendue sont notés sans aucun nom ; bandeau, tableau, export | #31 | 10 min | faite le 8 décembre 2026 |
| [journal-conserver-et-effacer.md](journal-conserver-et-effacer.md) | Conserver le journal sur l'appareil, l'effacer seul ou avec toutes les données | #31 | 8 min | faite le 8 décembre 2026 |
| [journal-clavier-lecteur-ecran.md](journal-clavier-lecteur-ecran.md) | Bandeau et fenêtre du journal au clavier, au lecteur d'écran, en thème sombre et en anglais | #31 | 10 min | faite le 8 décembre 2026 |
| [version-affichee.md](version-affichee.md) | Numéro de version dans l'onglet, l'aide, le rapport et le fichier enregistré (EF-153) | #32 | 5 minutes | faite le 8 décembre 2026, revérifiée le 10 décembre 2026 (numéro 1.0.0) |
| [fichier-trop-recent.md](fichier-trop-recent.md) | Refus d'un fichier d'une version plus récente, lecture des anciens fichiers (RG-65) | #32 | 5 minutes | faite le 8 décembre 2026, revérifiée le 10 décembre 2026 (numéro 1.0.0) |
| [champs-inconnus-garde-fou.md](champs-inconnus-garde-fou.md) | Avertissement et confirmation avant de perdre des données inconnues (EF-154) | #32 | 15 minutes | faite le 8 décembre 2026, revérifiée le 10 décembre 2026 (numéro 1.0.0) |
| [rapport-entete.md](rapport-entete.md) | Le titre et la note du rapport d'état se lisent sans chevauchement (EF-88) | #43 | 3 minutes | faite le 10 décembre 2026 |
| [nouveau-nom.md](nouveau-nom.md) | Le logiciel s'appelle OpenPilojet et garde vos données | #50 | 5 minutes | faite, validation reçue le 10 décembre 2026 |
| [publication-version.md](publication-version.md) | Publication d'une version sur GitHub, au moment de publier (EX-42) | #32 | 15 minutes | 1.0.0 puis 1.0.1 publiées le 10 décembre 2026 |
| [fenetres-02-corps-long-clavier.md](fenetres-02-corps-long-clavier.md) | Un long message qui déborde se rejoint avec Tab et défile au clavier (EF-160) | #34 | 6 minutes | faite, validation reçue le 10 décembre 2026 |
| [webkit-01-clic-apres-saisie.md](webkit-01-clic-apres-saisie.md) | Sous Safari, le premier clic sur un bouton compte juste après la saisie de la date « Début projet » | #23 | 5 minutes | faite le 8 décembre 2026 (WebKit Playwright sous Windows) |
| [webkit-02-erreur-masquee.md](webkit-02-erreur-masquee.md) | Sous Safari, une erreur masquée par le navigateur est tout de même signalée et notée | #24 | 5 minutes | faite, validation reçue le 10 décembre 2026 |
| [La légende reste en bas de la fenêtre](ecran-legende-fixee-en-bas.md) | La légende est fixée en bas de la fenêtre, toujours visible ; la liste et le Gantt prennent la hauteur restante. | ergonomie de l'écran (PR #33) | 5 minutes | faite le 8 décembre 2026 |
| [En plein écran, la légende se replie](ecran-legende-plein-ecran.md) | En plein écran du Gantt, la légende reste en bas et se replie ou se déplie par son titre. | ergonomie de l'écran (PR #33) | 4 minutes | faite le 8 décembre 2026 |
| [Petits écrans et zoom de 200 %](ecran-petits-ecrans-et-zoom.md) | Sous 901 × 560 px (téléphone, zoom de 200 %), la page garde son défilement ordinaire ; l'impression ne change pas. | ergonomie de l'écran (PR #33) | 10 minutes | faite le 8 décembre 2026 (écarts du jour corrigés : fenêtre ouverte, défilement au doigt en écran étroit) |
| [Les boutons rangés en trois barres](ecran-trois-barres-par-theme.md) | Les commandes sont rangées en trois barres par thème (projet, commandes, affichage), dans l'ordre de lecture. | ergonomie de l'écran (PR #33) | 8 minutes | faite le 8 décembre 2026 |
| [« Fichier ▾ » et « Colonnes ▾ » au clavier](ecran-listes-fichier-et-colonnes.md) | Les listes dépliantes « Fichier ▾ » et « Colonnes ▾ » s'utilisent au clavier et à la souris. | ergonomie de l'écran (PR #33) | 6 minutes | faite le 8 décembre 2026 (EF-158 revérifiée) |
| [Changer de langue ne déplace pas les boutons](ecran-langue-sans-deplacement.md) | À largeur égale, passer du français à l'anglais laisse chaque bouton des barres à sa place. | ergonomie de l'écran (PR #33) | 6 minutes | faite le 8 décembre 2026 |
| [Repérer la légende](ecran-legende-reperable.md) | Le titre « Légende » s'affiche aussi hors plein écran, en tête de la légende. | ergonomie de l'écran (PR #33) | 3 minutes | faite le 8 décembre 2026 |
| [Régler la hauteur de la légende](ecran-hauteur-legende.md) | Une barre entre le planning et la légende règle leur hauteur, à la souris et au clavier ; double-clic pour l'automatique. | ergonomie de l'écran (PR #33) | 8 minutes | faite le 8 décembre 2026 |

## Ordre conseillé

Dans l'ordre des numéros (1 à 15) : chaque fiche part d'un fichier d'essai neuf, sauf la fiche 15, à faire en dernier. Les fiches Fenêtres 1 et Saisie 1 se font à tout moment.

## Mode d'emploi

1. Ouvrez OpenPilojet dans votre navigateur, puis importez le fichier indiqué en tête de fiche (« Fichier ▾ », puis « Importer »).
2. Suivez les étapes dans l'ordre et cochez chaque case quand l'attendu est bien ce que vous voyez.
3. Une seule action par étape ; la valeur après « Attendu » est exacte.
4. En cas d'écart : notez le numéro de l'étape, ce que vous voyez et le navigateur.
5. Mettez « fait » dans la colonne Statut ci-dessus quand la fiche est entièrement cochée.
