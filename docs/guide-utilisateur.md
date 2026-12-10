# OpenPilojet – Guide utilisateur

Version 3 — 9 octobre 2026

## 1. Prise en main

OpenPilojet planifie un projet en jours ouvrés, calcule les dates, le chemin critique et la charge des ressources, puis suit l'avancement. Tout tient dans un seul fichier, OpenPilojet.html, qui s'ouvre d'un double-clic dans Chrome, Edge, Firefox ou Safari, sans installation, sans compte et sans connexion.

**Premier lancement.** L'application ouvre un projet minimal : « Nouveau projet », début à la date du jour, une tâche A de 10 jours « Renommer cette tâche… », une ressource « Ressource » et une catégorie « Général ». Rien n'est enregistré sur l'appareil tant que vous ne le demandez pas : pensez à exporter (section 12) ou à enregistrer dans la bibliothèque (section 13).

**Les zones de l'écran, de haut en bas :**

| Zone | Ce qu'elle contient |
| --- | --- |
| Onglets de projets | Un onglet par projet ouvert (dix au plus), un point ● s'il a des modifications non enregistrées, « + » pour en ouvrir un autre |
| Barre du projet | Nom du projet, « Début projet », Annuler / Rétablir, **Fichier ▾** (Nouveau, Importer, Exporter, Bibliothèque), thème, langue, réglages ⚙, aide ? |
| Barre des commandes | **Créer** (+ Tâche, + Jalon, + Récapitulative), **Projet** (Ressources, Catégories, Étiquettes, Calendrier), **Suivi** (Baselines, Tableau de bord, Rapport d'état, Versions, Imprimer le Gantt), **Charge** (gestion de la charge, badge des conflits, Résoudre…) |
| Barre de chiffres | Durée, début, fin, jours fériés et chômés, chemin critique, avancement global |
| Bandeau d'alertes | Conflits de ressources et avertissements de dates ; se masque par ✕ et se rouvre par le badge « n conflits » |
| Barre « Affichage » | Recherche, filtres, « Grouper par » ; liens, masquer les montants, étiquettes ; zoom ; replier la liste, **Colonnes ▾** (Figer, Choisir les colonnes…, Largeurs par défaut), tout replier ou déplier, trier ; plein écran du Gantt |
| Liste des tâches et grille de Gantt | Une ligne par tâche à gauche, sa barre à droite ; les deux défilent ensemble |
| Légende | Catégories, symboles, ressources et statuts ; toujours visible en bas de la fenêtre |
| Édition | Panneau à droite qui s'ouvre quand on choisit une tâche |

**Les listes « Fichier ▾ » et « Colonnes ▾ ».** Un clic (ou Entrée, Espace) déplie la liste sous le bouton ; Tab parcourt ses choix ; Échap, ou un clic ailleurs, la replie. Après un choix, la liste se replie d'elle-même.

![Écran principal avec le projet d'exemple Atlas : barre du haut, chiffres, alertes, liste et grille](img/02-principal.png)

Toutes les fenêtres (ressources, calendrier, tableau de bord…) se ferment par Échap, par la croix « × » en haut à droite ou par leur bouton, et rendent le focus au bouton qui les a ouvertes. Si vous avez commencé une saisie qui serait perdue (modification en masse, calendrier modifié), la croix et Échap demandent d'abord « Fermer sans enregistrer ? » ; « Continuer la saisie » est proposé par défaut, et le bouton « Annuler » ferme directement. Une modification de données s'annule par « Annuler » ou Ctrl + Z, jusqu'à 50 pas en arrière. Ctrl + Z et Ctrl + Y marchent aussi sans fermer les fenêtres qui modifient le projet directement (Ressources, Profils de coût, Catégories, Baselines…) : la fenêtre se met à jour. Dans un champ de texte, Ctrl + Z annule d'abord la frappe. Quand le contenu d'une fenêtre dépasse l'écran, seul son corps défile : le titre et la croix restent en haut. Tant qu'une fenêtre est ouverte, la page derrière ne défile pas, à la molette comme au doigt sur une tablette.

## 2. Créer et régler le projet

Un projet se définit par son nom, sa date de début et son calendrier ; tout le planning se recalcule dès que l'un d'eux change.

1. **Nom, description, emoji** : cliquez sur l'étiquette du projet dans la barre du haut. Le nom est obligatoire (60 caractères au plus), la description facultative (500 caractères), l'emoji se choisit parmi 20 propositions, au clavier comme à la souris.
2. **Début du projet** : champ « Début projet ». Un samedi ou un jour férié est accepté ; les tâches commencent alors au premier jour ouvré suivant, et la date saisie reste affichée.
3. **Calendrier** : bouton « Calendrier ». Vous y réglez :
   - la semaine de travail (cases du lundi au dimanche, au moins un jour coché) ;
   - le jeu de jours fériés : France métropolitaine (défaut), France Alsace-Moselle (plus le Vendredi saint et le 26 décembre), Belgique, Allemagne (jours nationaux), Royaume-Uni (Angleterre et pays de Galles), États-Unis (jours fédéraux), Suisse ou Aucun. Au Royaume-Uni, un jour férié tombant un week-end est remplacé par le premier jour de semaine libre qui suit, comme le fixe l'administration britannique ; les jours exceptionnels d'une année (couronnement, par exemple) ne sont pas inclus. Aux États-Unis, les dates sont celles « observées » : un férié un samedi est pris le vendredi, un férié un dimanche le lundi. En Suisse, seul le 1er août est férié par la loi fédérale ; le jeu contient aussi les jours observés dans presque tous les cantons (Nouvel An, Vendredi saint, Ascension, Noël). Le lundi de Pâques, le lundi de Pentecôte, le 26 décembre et les autres jours propres à un canton s'ajoutent comme « jours chômés ajoutés » ;
   - les jours chômés ajoutés (pont, fermeture, férié d'un autre pays) et les jours travaillés exceptionnels, en date seule ou en plage, avec un libellé.

L'aperçu mensuel de la fenêtre grise les jours non travaillés et nomme les jours fériés ; rien n'est appliqué avant « Enregistrer ». Une même date ne peut pas être à la fois chômée et travaillée. Un jour travaillé exceptionnel l'emporte sur tout : un samedi déclaré travaillé compte dans les durées.

![Fenêtre Calendrier : semaine de travail, jours fériés, jours chômés et aperçu du mois](img/09-calendrier.png)

**Toutes les durées se comptent en jours ouvrés** : une tâche de 5 jours qui commence un lundi finit le vendredi ; si un jour férié tombe dans la semaine, elle finit le lundi suivant.

## 3. Tâches, jalons et récapitulatives

Le planning se construit avec trois types d'éléments : la **tâche** (un travail qui dure de 1 à 3 650 jours ouvrés), le **jalon** (un événement de durée nulle, affiché en losange ◆) et la **récapitulative** (un groupe de tâches dont les dates et l'avancement se calculent).

### Ajouter

Dans le groupe **Créer**, « + Tâche », « + Jalon » ou « + Récapitulative » crée l'élément aussitôt et ouvre son édition, le nom prêt à être saisi. L'identifiant est proposé dans la suite A, B… Z, AA, AB. Si une récapitulative est sélectionnée, l'élément s'y range. « Annuler » (Ctrl + Z) retire un ajout fait par erreur.

### Modifier

Un clic sur le nom d'une ligne, sur sa barre ou son jalon (ou Entrée au clavier) ouvre le panneau d'édition. Rien n'est appliqué avant **Enregistrer** ; **Annuler** ou Échap ferme sans rien changer. Si un champ est refusé, rien n'est enregistré : le message s'affiche sous le champ (par exemple « Durée (jours ouvrés) : entier de 1 à 3 650. ») et le curseur y va.

| Champ | Ce qu'il faut savoir |
| --- | --- |
| Identifiant | 1 à 12 caractères A-Z, 0-9, point, tiret, tiret bas, unique. Le renommer met à jour les liens des autres tâches et les baselines. |
| Nom | Obligatoire, 200 caractères au plus |
| Type | Tâche ou jalon (une récapitulative reste récapitulative) |
| Récapitulative parente | Range la tâche dans un groupe (5 niveaux au plus) |
| Durée | En jours ouvrés, tâches seulement |
| Prédécesseurs | Liens vers d'autres tâches, avec type et délai (section 4) |
| Affectations | Ressources et taux d'occupation (section 5) |
| Catégorie | Donne sa couleur à la barre |
| Avancement | Curseur et champ liés, de 0 à 100 % ; case « Atteint » pour un jalon |
| Date imposée, Ne pas commencer avant, Échéance | Contraintes de dates (section 4) |
| Début réel, fin réelle | Suivi (section 9) |
| Budget, coût réel cumulé | Montants d'une **tâche** (jamais d'un jalon ni d'une récapitulative, dont les montants sont la somme de leurs tâches). Voir « Budget et coûts » plus bas |
| Étiquettes | Mots-clés séparés par des virgules (10 par tâche), avec suggestions tirées du projet |
| Notes, commentaires | Notes libres (2 000 caractères) et journal de commentaires datés ; une icône 📝 les signale sur la ligne |

![Panneau d'édition d'une tâche : prédécesseur en lien début-début avec délai, affectation à 50 %](img/03-edition.png)

### Hiérarchie

- **Mettre en retrait** (bouton de l'édition, Ctrl + Maj + →) : la tâche devient enfant de la récapitulative située juste au-dessus. **Remonter d'un niveau** (Ctrl + Maj + ←) fait l'inverse.
- **Regrouper sous une récapitulative** (barre de sélection) crée un groupe au-dessus de plusieurs tâches du même niveau.
- Le chevron ▾ / ▸ replie ou déplie un groupe ; « Tout replier » et « Tout déplier » agissent sur tous. Un groupe replié garde ses dates et son avancement.
- Une récapitulative n'a ni durée saisie, ni lien, ni ressource : son édition affiche ses valeurs « calculées ».

### Réordonner, trier, dupliquer, supprimer

- **Monter / Descendre** dans l'édition, ou glisser-déposer une ligne de la liste. Une récapitulative se déplace avec tout son contenu. L'ordre compte : à charge égale, la tâche la plus haute passe en premier.
- **Trier** (barre « Affichage ») range la liste pour que chaque prédécesseur soit avant ses successeurs, après une confirmation qui rappelle cet effet sur la priorité.
- **Dupliquer** (Ctrl + D) place une copie « (copie) » juste dessous, sans avancement, dates réelles ni commentaires ; une récapitulative est copiée avec tout son contenu.
- **Supprimer** (bouton ou Suppr) demande une confirmation qui nomme la tâche (ou, pour plusieurs, les cinq premières puis le nombre des autres) et compte les tâches qui perdront un prédécesseur. Pour une récapitulative, vous choisissez de supprimer aussi ses tâches ou de les conserver. La touche Suppr agit sur ce qui est **sélectionné** ; la ligne qui a le focus n'est visée que s'il n'y a aucune sélection, et elle ne remplace jamais une sélection existante.

Les lignes « Jalon Début » et « Jalon Fin », en tête et en pied de liste, sont automatiques : elles montrent le début du projet et la fin du planning.

## 4. Liens et contraintes de dates

Les dates ne se saisissent pas : OpenPilojet les calcule à partir des liens, des contraintes et des ressources. Une tâche sans lien commence au début du projet.

### Les liens

Dans l'édition, choisissez un prédécesseur dans la liste puis « Ajouter le prédécesseur ». Chaque lien a un type et un délai en jours ouvrés, de −365 à +365 (positif pour attendre, négatif pour chevaucher). Exemples avec A du lundi 5 au vendredi 9 janvier 2026 :

| Type | Effet | B (3 j) lié à A |
| --- | --- | --- |
| Fin → début (FD) | B commence après la fin de A (cas le plus courant) | du 12 au 14/01 ; avec +2 : du 14 au 16/01 ; avec −1 : dès le 09/01 |
| Début → début (DD) | B commence au plus tôt avec A | du 05 au 07/01 ; avec +2 : du 07 au 09/01 |
| Fin → fin (FF) | B finit au plus tôt avec A | du 07 au 09/01 |
| Début → fin (DF) | B finit au plus tôt la veille ouvrée du début de A | utile pour un approvisionnement « juste à temps » |

La colonne « Dépendances » écrit les liens « A » (FD sans délai), « C DD+2 » ou « D FF−1 ». Un lien qui créerait une boucle est refusé avec le chemin, par exemple « Cette dépendance créerait la boucle A → B → A ». Une récapitulative ne se lie pas : liez ses tâches.

Un jalon lié en FD se place le jour même de la fin de son prédécesseur ; la tâche qui suit un jalon commence le jour ouvré suivant.

### Les contraintes

| Contrainte | Symbole | Effet |
| --- | --- | --- |
| Date imposée | 📌 | La tâche commence ce jour-là (ou le jour ouvré suivant), quoi que disent ses liens et ses ressources. Si elle contredit un lien, la ligne porte ⚠ et le bandeau l'explique : « B commence le 06/01 avant la fin de A (09/01) ». |
| Ne pas commencer avant | ⏳ | La tâche ne commence pas avant cette date ; sans effet si le calcul donne déjà plus tard. |
| Échéance | 🚩 | Ne déplace jamais la tâche. Si la fin la dépasse, le drapeau passe au rouge, la ligne indique « échéance dépassée », le bandeau donne les dates et la tâche devient critique. |

Au clavier, Alt + → et Alt + ← déplacent la date imposée de la tâche sélectionnée d'un jour ouvré ; à la souris, glissez sa barre (section 6).

## 5. Ressources et charge

Une ressource (personne ou équipe) travaille dans la limite de sa capacité ; OpenPilojet repère chaque jour où elle est surchargée ou absente, et vous laisse arbitrer.

### Gérer les ressources

Bouton **Ressources** : ajouter, renommer, changer le rôle, la capacité (1 à 100 %) et la couleur (10 teintes), supprimer ; dès qu'un profil de coût existe, choisir aussi le profil (voir « Profils de coût et taux des ressources » plus bas). Un nom déjà pris, majuscules comprises, est refusé. Renommer ne casse aucune affectation. Supprimer une ressource utilisée demande une confirmation qui dit combien de tâches deviendront « sans ressource ».

Le bouton **Fiche** d'une ressource montre son avatar, ses tâches avec leurs dates, sa charge totale en jours-personne, sa capacité et ses **absences** (date de début, date de fin facultative, libellé), triées par date. Une capacité inférieure à un taux déjà affecté est refusée avec le nom de la tâche en cause.

Les noms de ressources peuvent être des données personnelles : préférez des prénoms, des initiales ou des fonctions. Un **taux nominatif** rattaché à une personne nommée l'est aussi (il révèle ce qu'elle coûte) : réservez-le aux prestataires externes, comme le prévoit la décision de valorisation par profil.

### Affecter

Dans l'édition d'une tâche, rubrique **Affectations** : choisissez une ressource, « Ajouter la ressource », puis réglez son taux (1 à 100 %, jamais plus que sa capacité). Une tâche peut avoir jusqu'à 10 ressources. Deux tâches à 50 % chacune peuvent se dérouler en même temps pour la même personne.

### Choisir la gestion de la charge

La liste **Charge des ressources** de la barre du haut propose trois modes. Le choix est enregistré avec le projet et s'annule comme une modification.

| Mode | Ce que fait OpenPilojet | Quand le choisir |
| --- | --- | --- |
| Lissage dans la marge (défaut) | Décale une tâche surchargée seulement dans sa marge : la fin du projet ne bouge pas d'elle-même. Une surcharge qui ne tient pas dans la marge reste un conflit, signalé « B ne tient pas dans sa marge ». | Vous voulez garder la date de fin et arbitrer vous-même. |
| Nivellement automatique | Décale les tâches jusqu'à ce qu'aucune ressource ne soit surchargée, dans l'ordre de la liste, quitte à repousser la fin. | Vous voulez un planning réaliste sans conflit. |
| Sans nivellement | Ne déplace rien : chaque chevauchement au-delà de la capacité est un conflit. | Vous voulez voir les besoins bruts. |

Une tâche décalée l'indique sur sa ligne, par exemple « 3 j de décalage (Alice : surcharge) », et son édition précise quand elle commencerait sans ce décalage. Les tâches à date imposée, les jalons et les tâches sans ressource ne sont jamais décalés.

### Conflits et résolution

Un conflit est une période où une ressource dépasse sa capacité (« Alice est à 200 % du 07/01 au 09/01 (A, B) ») ou travaille pendant une absence (« Alice : absence du 12/01 au 13/01 pendant C »). Les lignes et les barres concernées portent ⚠ et « en conflit » ; le badge « n conflits » apparaît dans la barre du haut.

**Résoudre…** ouvre une fenêtre qui propose, pour chaque conflit, des corrections déjà simulées, des plus efficaces aux plus coûteuses, avec leur effet : conflits restants et décalage de la fin du projet.

- déplacer la date imposée en cause au premier jour où les ressources sont libres, ou la lever ;
- confier la tâche à une autre ressource libre sur toute sa période ;
- arbitrer : « faire passer A avant B », ce qui ajoute à B un lien fin-début A → B, visible et retirable ;
- pour tout le projet : passer en nivellement automatique.

Rien ne change avant votre clic sur **Appliquer** ; chaque correction s'annule par « Annuler ».

![Fenêtre Résoudre les conflits : propositions simulées avec leur effet](img/05-resoudre.png)

### Profils de coût et taux des ressources

Pour valoriser le travail des ressources, OpenPilojet calcule un **coût** à côté du budget que vous saisissez : jours ouvrés de chaque tâche × taux d'occupation × taux du jour. Rien ne change dans un projet qui n'a ni profil ni taux.

- **Profils de coût** (bouton **Profils de coût…** de la fenêtre **Ressources**). Un profil regroupe les ressources qui ont le même **taux moyen par jour ouvré**, tel que le fixe la comptabilité (par exemple « Analyste 400,00 € », « Développeur 450,00 € »). Chaque ressource choisit son profil dans la colonne **Profil de coût**. Un nom de profil est unique (majuscules ignorées) ; 50 profils au plus. Donnez-lui un **intitulé de fonction** (par exemple « Chef de projet »), jamais le nom d'une personne.
- **Lignes de taux datées.** Un taux peut changer en cours de projet. Un profil a une ligne « Depuis le début » et, au besoin, d'autres lignes « À partir du… » (10 au plus, une seule par date). Le coût se calcule **jour ouvré par jour ouvré** au taux en vigueur ce jour-là : une tâche de 5 jours d'un lundi à un vendredi, avec 400,00 € puis 420,00 € à partir du jeudi, coûte 3 × 400,00 + 2 × 420,00 = 2 040,00 €. Un taux va de 0 à 1 000 000,00 par jour.
- **Taux nominatif** (exception pour un prestataire externe). Dans la fiche d'une ressource, des lignes de taux qui lui sont propres **remplacent** celles de son profil ; « Supprimer le taux nominatif » rend la main au profil.
- **Où lire le coût.** Dans la fiche d'une tâche (sous les affectations, « selon le planning enregistré »), dans la fiche d'une ressource (jours-personne et coût de chacune de ses tâches) et dans l'onglet **Budget** du tableau de bord (section **Coût des ressources**).
- **Jours-personne** : 10 jours à 50 % font 5 jours-personne (notés « j-p »). Le coût d'une affectation est arrondi **une seule fois** au centime, moitié vers le haut : 1 jour à 33 % de 123,45 € donne 40,74 €. Une récapitulative somme ses tâches ; un jalon ne coûte rien.
- **Ressource sans taux.** Elle n'est pas valorisée (0) mais **toujours signalée** : « sans taux » dans les listes, « Total partiel : n affectations n'ont pas de taux pour tous leurs jours » dans l'onglet Budget. Un zéro n'est jamais présenté sans explication.
- **Le budget saisi reste la référence.** Le coût calculé des ressources **ne modifie jamais** le budget des tâches, le BAC, la valeur acquise ni les baselines : l'onglet Budget compare le BAC saisi au coût des ressources et montre l'écart (le BAC comprend aussi ce qui n'est pas du travail de ressource, comme une licence). Vous ajustez le budget vous-même si vous le souhaitez.
- **Coût réel estimé.** Le tableau par ressource donne aussi le coût prévu × l'avancement de la tâche. C'est une **estimation indicative** : elle n'entre ni dans le coût réel (qui reste les factures engagées saisies sur la tâche, comme dans le cours) ni dans les indicateurs de valeur acquise.
- Un taux est un **montant** : il se masque avec « Masquer les montants » (un taux s'affiche alors `••••` et ne se modifie pas) et ne figure dans un fichier qu'avec « Inclure les montants » (section 12).

## 6. La grille de Gantt

Chaque tâche y est une barre placée sur un axe de jours calendaires ; on peut la déplacer, l'allonger et la lier directement à la souris ou au doigt.

### Lire la grille

| Élément | Signification |
| --- | --- |
| Barre colorée | Tâche, dans la couleur de sa catégorie ; la partie rayée montre l'avancement |
| Barre rouge avec halo, ● sur la ligne | Tâche critique : tout retard repousse la fin du projet |
| Contour pointillé et ⚠ | Tâche en conflit de ressource |
| Crochet noir | Récapitulative |
| Losange ◆ plein ou creux | Jalon atteint ou non |
| Fine bande sous la barre | Dates réelles, dans la couleur de la première ressource |
| Très fines barres en dessous | Baselines affichées (section 10) ; leur nom s'affiche au survol |
| Flèches | Liens ; rouges entre deux tâches critiques. Un clic sur une flèche ouvre le lien dans l'édition. |
| Ligne rouge verticale | Aujourd'hui |
| Colonnes grisées | Week-ends, jours fériés et chômés ; l'en-tête d'une semaine qui contient un jour férié est surligné et le nomme au survol et au focus |

L'infobulle d'une barre (au survol, ou au focus clavier) donne dates prévues et réelles, durée, avancement, statut, prédécesseurs, ressources, marge, baselines, début des notes et étiquettes ; Échap la ferme.

### Zoom et affichage

- Zoom de 20 à 400 % : boutons − et +, ↺ pour revenir à 100 %, touches + et −, ou Ctrl + molette sur la grille. Au-dessous de 60 %, la grille passe en vue mois ; les libellés de mois s'abrègent selon la place disponible (« nov. 2026 », « nov. 26 », « 11/26 », « 11 »).
- **Liens : ON / OFF** affiche ou masque les flèches.
- **Replier la liste** donne toute la largeur à la grille.
- **Largeur de la liste.** Tirez la barre verticale qui sépare la liste du Gantt (au doigt, elle est plus large), ou placez-vous dessus et utilisez les flèches gauche et droite (Maj : par pas de 100 px). Un double-clic, ou la touche Début, rétablit la largeur automatique. La liste garde au moins 200 px, le Gantt aussi.
- **Colonnes de dates.** Après la durée, la liste affiche **Début**, **Fin** (dates prévues calculées), **Début réel** et **Fin réel** (saisies dans la fiche ; vides sinon). Ajouter une ligne sous une récapitulative déjà au cinquième niveau est refusé avec un message, au lieu de la placer en tête de liste.
- **Saisie.** Dans une fiche, le texte d'un champ est sélectionné quand vous y arrivez : le premier caractère tapé remplace l'ancien contenu.
- **Largeur des colonnes.** Tirez le bord droit d'un en-tête de colonne, ou utilisez les flèches sur la poignée ; chaque colonne peut aller de quelques dizaines de pixels jusqu'à 1 000 px (nom). Un double-clic sur la poignée, ou la touche Début, rétablit la largeur par défaut de cette colonne (les autres gardent la leur) ; **Largeurs par défaut** (liste **Colonnes ▾**) rétablit toutes les largeurs.
- **Choisir et ordonner les colonnes.** **Choisir les colonnes…** (liste **Colonnes ▾**) ouvre la liste des 12 colonnes : cochez celles à afficher, et déplacez-les avec les boutons ↑ et ↓ (au clavier comme à la souris). L'identifiant et le nom sont obligatoires : ils ne se masquent pas, mais se déplacent. Le choix est **enregistré dans le projet** (et dans son export), s'annule comme une modification, et **Rétablir l'ordre d'origine** le retire. Sans choix, Budget et Coût réel n'apparaissent que si le projet contient un montant.
- **Figer des colonnes.** Le choix **Figer** de la liste **Colonnes ▾** garde à l'écran la première colonne, ou les deux premières, de la liste telle que vous l'avez ordonnée, quand vous faites défiler la liste vers la droite : pratique avec une liste étroite.
- **Plein écran du Gantt.** Le bouton **Plein écran du Gantt** donne toute la fenêtre à la liste et au Gantt ; seuls restent un zoom avant et arrière, le bouton **Quitter le plein écran** (ou Échap) et la légende, repliable par son titre. Le reste de la page est masqué pendant ce temps. Pour utiliser tout l'écran, passez aussi le navigateur en plein écran (F11 sur la plupart des navigateurs).
- Ces réglages valent pour la session : ils ne sont pas enregistrés dans le projet ni dans le navigateur.

### Gestes

| Geste | Résultat |
| --- | --- |
| Glisser une barre ou un jalon | Fixe sa date imposée au jour visé ; une barre fantôme et une infobulle montrent la date pendant le geste |
| Tirer le bord droit d'une barre | Change sa durée |
| Tirer d'une poignée ronde (début à gauche, fin à droite) vers celle d'une autre barre | Crée un lien : fin → début, début → début, fin → fin ou début → fin selon les poignées |
| Tirer le petit triangle sous la barre | Règle l'avancement par pas de 5 % (de 1 % avec Maj) |

Dans un projet de plus de 300 lignes, les poignées ne sont pas dessinées d'avance, pour garder un affichage rapide : elles apparaissent au survol ou au focus d'une barre, et **dès qu'une barre est sélectionnée ou touchée**. Sur une tablette, touchez d'abord la barre : ses poignées s'affichent, puis vous les attrapez.

Après chaque geste, un message confirme le résultat avec un bouton **Annuler**. Échap abandonne le geste en cours. Au doigt, un appui de 0,3 seconde saisit la barre. Les gestes sont désactivés en vue mois. Aucun geste n'est indispensable : tout se fait aussi dans l'édition ou au clavier (Alt + flèches pour la date, Alt + Maj + flèches pour la durée).

### Légende

Sous la grille, la légende reprend les catégories, les symboles (critique ●, date imposée 📌, ne pas commencer avant ⏳, échéance 🚩, jalon ◆, conflit ⚠, baseline, aujourd'hui), les ressources et les statuts.

Elle commence par son titre **Légende**. Sur un écran d'ordinateur, la légende est **fixée en bas de la fenêtre** : elle reste visible sans faire défiler la page, et la liste et le Gantt prennent toute la hauteur au-dessus. Si elle est longue (beaucoup de ressources ou de catégories), elle défile dans sa propre zone : à la souris, ou au clavier en y arrivant par Tab puis avec les flèches.

**Régler la hauteur de la légende.** Une barre horizontale sépare la liste et le Gantt de la légende. Tirez-la vers le haut pour agrandir la légende, vers le bas pour agrandir le Gantt. Au clavier : allez sur la barre avec Tab, puis utilisez les flèches haut et bas (Maj + flèche pour aller plus vite). Un double-clic sur la barre, ou la touche Début, rend la hauteur automatique. Le Gantt garde toujours au moins 200 px et la légende au moins une ligne. Le réglage vaut jusqu'à la fermeture de la page ; il n'est pas enregistré. La barre n'apparaît pas en plein écran du Gantt, sur un téléphone ni avec un zoom de 200 %. En **plein écran du Gantt**, cliquez sur son titre **Légende** pour la replier et gagner de la place, puis de nouveau pour la déplier ; elle est de nouveau dépliée à la sortie du plein écran. Sur un téléphone ou avec un zoom du navigateur de 200 %, la page défile normalement et la légende suit le Gantt.

## 7. Sélection multiple, modification en masse, copier-coller

Plusieurs tâches se modifient en une seule opération, annulable d'un seul « Annuler ».

**Sélectionner.** Ctrl + clic (Cmd + clic sur Mac) ajoute ou retire une ligne ; Maj + clic sélectionne une plage ; Ctrl + A sélectionne toutes les lignes affichées ; Maj + ↑ / ↓ étend la sélection au clavier ; Échap ou « Effacer la sélection » la vide. Dès deux lignes, une barre « n tâches sélectionnées » apparaît avec : Modifier en masse, Dupliquer, Mettre en retrait, Remonter d'un niveau, Regrouper sous une récapitulative, Supprimer.

**Modifier en masse.** Seuls les champs remplis s'appliquent : catégorie ; ressource à ajouter, à retirer ou qui remplace toutes les autres (avec son taux) ; avancement ; étiquette à ajouter ou à retirer ; décalage des dates imposées de n jours ouvrés ; « ne pas commencer avant » ; échéance. Si une seule tâche refuse une valeur (par exemple un taux au-dessus de la capacité), rien n'est appliqué et le message liste les tâches en cause.

**Copier-coller.** Ctrl + C copie la sélection, avec ses liens internes, et aussi en texte tabulé lisible par un tableur. Ctrl + V colle après la sélection avec de nouveaux identifiants. Le texte tabulé ne contient **pas** les montants (comme un export, il faut les demander explicitement) ; coller ou dupliquer dans OpenPilojet conserve en revanche le budget et le coût réel des tâches copiées. Vous pouvez aussi coller des lignes copiées depuis Excel ou LibreOffice : avec une ligne d'en-tête, les colonnes sont reconnues (Nom, Durée, Prédécesseurs, Ressources…) ; sans en-tête, l'ordre attendu est nom, durée, prédécesseurs, ressources, catégorie, avancement, étiquettes. Les lignes invalides sont listées avant le collage.

## 8. Rechercher, filtrer, regrouper

Recherche, filtres et regroupements changent seulement ce qui est affiché : aucune date, aucun calcul, aucun chiffre du projet ne bouge, et rien n'est enregistré dans le fichier.

- **Rechercher** : la touche « / » place le curseur dans le champ. OpenPilojet garde les tâches qui contiennent tous les mots saisis, sans tenir compte des majuscules ni des accents, dans l'identifiant, le nom, les ressources, la catégorie, les étiquettes et les notes. Les autres lignes sont masquées, ou seulement atténuées si vous cochez « Surligner ». Entrée et Maj + Entrée passent au résultat suivant ou précédent ; Échap vide le champ.
- **Filtres** : statut, ressource (y compris « sans ressource »), catégorie, étiquette, type, « critiques seulement », « en conflit ou avec avertissement », période. Plusieurs valeurs d'un même critère s'additionnent ; plusieurs critères se cumulent. Les filtres actifs deviennent des pastilles qu'un clic retire, et le compteur indique par exemple « 7 sur 41 ». La barre de chiffres précise alors qu'elle porte sur le projet entier.
- **Grouper par** ressource, catégorie ou statut : chaque groupe a un en-tête repliable avec son nombre de tâches, sa durée totale et son avancement. Une tâche à deux ressources figure dans les deux groupes. Par ressource, les absences sont hachurées sur l'en-tête. La hiérarchie est suspendue tant qu'on regroupe : monter, descendre et changer de niveau sont alors indisponibles.
- **Étiquettes** (case de la barre « Affichage ») affiche les étiquettes en pastilles dans la liste ; le bouton « Étiquettes » de la barre du haut les liste avec leur nombre d'usages, pour les renommer ou les supprimer partout.

![Liste filtrée sur « En retard » et regroupée par ressource, pastilles de filtres et compteur](img/13-filtres-groupes.png)

## 9. Suivre l'avancement

Le suivi repose sur deux saisies, l'avancement et les dates réelles ; OpenPilojet en déduit statuts, écarts et indicateurs.

- **Avancement** : curseur ou champ de 0 à 100 % dans l'édition, ou petit triangle sous la barre. Pour un jalon, la case « Atteint ».
- **Dates réelles** : début et fin réels. Saisir une fin réelle porte l'avancement à 100 % ; ramener ensuite l'avancement sous 100 % efface la fin réelle, avec un message. Une fin réelle avant le début réel est refusée.

**Statuts**, écrits sur chaque ligne et identiques partout :

| Statut | Règle |
| --- | --- |
| Terminé | Avancement de 100 % (jalon atteint) |
| En retard | Pas terminée et fin prévue déjà passée |
| En cours | Avancement supérieur à 0 |
| Pas démarré | Avancement nul alors que le début prévu est arrivé |
| À venir | Le début prévu est dans le futur |

**Écart** (tableau de suivi) : nombre de jours ouvrés entre la fin prévue et la fin réelle, « +2 j » pour un retard, « −2 j » pour une avance. Une tâche en retard sans fin réelle a un écart provisoire jusqu'à aujourd'hui, marqué « en cours ».

**Avancement global** (barre de chiffres) : moyenne simple des avancements des tâches, chacune comptant pour une, quelle que soit sa durée. Une tâche de 2 jours terminée et une de 8 jours non commencée donnent 50 %. Il en va de même de l'avancement d'une récapitulative (moyenne simple de ses tâches) et de l'avancement prévu à ce jour du rapport d'état (part écoulée de chaque tâche, en moyenne).

**Chemin critique** : la chaîne des tâches sans marge, affichée dans la barre de chiffres sous la forme « A → C → E ». La marge tient compte des liens, des ressources (une tâche que le nivellement a placée après une autre en dépend), des échéances et des dates imposées.

**Alertes** : le bandeau regroupe conflits de ressources, dates imposées qui contredisent un lien, surcharges non lissées et échéances dépassées ; chaque cas nomme les tâches et les dates.

### Budget et coûts

Chaque tâche peut recevoir un **budget** (ce qu'elle doit coûter) et un **coût réel cumulé** (les factures engagées ou payées à ce jour, à saisir vous-même : OpenPilojet ne le calcule pas). Ils se saisissent dans le groupe « Budget » de la fiche, ou pour plusieurs tâches à la fois par « Modifier en masse ».

- **Format** : un montant en unités, deux décimales au plus (`1 234,56` ou `1234.56`), jamais négatif, `50 000 000 000,00` au plus. Un montant refusé est expliqué sous le champ.
- **Devise et provision** : dans les réglages du projet (clic sur son nom), le symbole de la devise (1 à 5 caractères, `€` par défaut) et une **provision globale**, réserve de budget qui n'appartient à aucune tâche. Le budget total est le BAC (somme des budgets des tâches) plus la provision.
- **Liste** : les colonnes « Budget » et « Coût réel » apparaissent dès qu'un montant existe (ou si vous les avez choisies avec **Choisir les colonnes…**) et affichent chacune leur montant (elles se redimensionnent séparément). À partir de 1 000 000,00, la liste et l'axe de la courbe passent en forme abrégée (français : `1,23 M €`, `2,5 Md €` ; anglais : `€1.23M`, `€2.5B`) ; la fiche, les tableaux et les fichiers gardent toujours le montant complet. Une récapitulative affiche la somme de ses tâches.
- **Courbe des coûts** (onglet Budget du tableau de bord) : le réel cumule le coût réel des tâches terminées, à leur date de fin réelle (une tâche terminée sans date de fin réelle compte dans la période en cours, ou dans la dernière période si la date du jour dépasse la fin du projet). Cochez **Inclure le coût réel des tâches en cours** pour y ajouter, dans la période en cours, le coût déjà engagé des tâches non terminées ; la case est décochée par défaut.
- **Masquer les montants** : le bouton de la barre du haut, ou celui de l'en-tête des fenêtres Tableau de bord, Baselines et Rapport d'état, remplace tous les montants par `••••` à l'écran (utile en réunion ou en partage d'écran) ; un champ de montant (budget, coût réel, provision, ETC, taux) devient alors un simple texte `••••`, lu « montant masqué », qu'on ne peut pas modifier. Il ne change aucune donnée et se mémorise sur votre poste. Il ne s'applique pas aux fichiers, impressions et copies : voir la section 12.
- OpenPilojet **ne remplace pas une comptabilité de projet** : ce sont des montants de suivi saisis à la main.

## 10. Baselines et versions

Une baseline fige les dates du planning pour les comparer plus tard ; une version garde tout le projet pour pouvoir y revenir.

**Baselines** (bouton « Baselines », dix au plus, dont trois affichées sur chaque vue) :

- « Capturer une baseline » copie aussitôt les dates calculées de toutes les tâches sous le nom « Baseline 1 », « Baseline 2 »…, que vous pouvez changer dans la liste, comme sa couleur.
- Deux cases par baseline : l'afficher sur le Gantt (fine barre sous chaque tâche) et sur la courbe en S (en pointillé). **Trois baselines au plus sont affichées sur chaque vue** : une quatrième case est refusée avec un message, et une baseline capturée alors que trois sont déjà affichées n'apparaît pas (cochez-la après en avoir décoché une autre). Un fichier qui en demande davantage est ramené à trois à l'ouverture.
- La **première baseline capturée est la baseline « initiale »** (pastille « Initiale »), le plan d'origine du projet. Sa suppression demande une confirmation renforcée. Capturez-la avant que le projet ne dérive.
- La case **Référence** désigne la baseline sur laquelle se calcule la valeur acquise (onglet Budget) ; par défaut l'initiale. Ce choix est enregistré dans le projet et s'annule comme une modification.
- Une baseline ne bouge plus quand le planning change ; seul le renommage d'un identifiant de tâche y est reporté. Une tâche créée après la capture n'a pas de barre de baseline.
- Une baseline fige aussi le **budget** des tâches et la provision ; la fenêtre affiche son **BAC**, à comparer au BAC actuel du projet. Le coût réel n'est pas figé.
- Le tableau de suivi et le rapport d'état comparent la fin prévue à celle de la baseline choisie.

**Versions** (bouton « Versions », dix au plus) : donnez un nom et cliquez sur « Enregistrer l'état actuel ». La liste montre nom, date et nombre de tâches. « Restaurer » remplace le projet par la version après confirmation, et s'annule par « Annuler ». Les versions sont enregistrées dans le fichier exporté.

## 11. Tableau de bord, charge, rapport d'état, impression

Quatre vues servent à rendre compte : le tableau de bord pour piloter, la charge pour les ressources, le rapport d'état pour informer, l'impression pour afficher le planning.

### Tableau de bord, onglet « Synthèse »

- Quatre indicateurs : avancement global, tâches terminées, en cours, en retard.
- **Courbe en S** : cumul prévu et cumul réel en pourcentage, par semaine ou par mois, avec le repère « Aujourd'hui » et les baselines cochées en pointillé. Chaque tâche vaut un point, acquis quand elle est terminée : à sa fin prévue pour la courbe prévue (et celle d'une baseline), à sa fin réelle pour la courbe réelle. Seules les tâches à 100 % comptent dans la courbe réelle ; un avancement partiel n'y figure pas, mais il est dans l'avancement global. Une tâche à 100 % sans fin réelle compte dans la période en cours. Les flèches ← / → parcourent les périodes au clavier. « Afficher les valeurs » ouvre le tableau des chiffres de la courbe.
- **Tableau de suivi** : une ligne par tâche (avancement, début et fin prévus, dates réelles, écart, statut), triable par un clic sur l'en-tête de colonne. La liste « Écart vs baseline » ajoute la différence de fin avec la baseline choisie.

### Tableau de bord, onglet « Budget »

Cet onglet n'apparaît que si au moins un montant ou un taux de ressource est saisi, ou si le projet contient un point de situation (un projet rouvert depuis un export « sans montants » garde ainsi ses indices CPI et SPI lisibles). Il affiche le BAC, la provision, le budget total, le coût réel total et le reste, un **budget par catégorie** (budget, coût réel, écart) et une **courbe en S des coûts**, par semaine ou par mois. Le budget d'une tâche est acquis à sa fin prévue (courbe prévue) ou à sa fin réelle (courbe réelle) ; le coût réel d'une tâche non terminée est compté dans le total mais pas dans la courbe, et la provision n'y figure pas. « Afficher les valeurs » donne les chiffres de la courbe.

**Coût des ressources** (même onglet, sous le tableau par catégorie, dès qu'un taux existe) : BAC saisi, coût calculé des ressources et écart, puis un tableau par ressource (profil, jours-personne, taux du jour, coût prévu, coût réel estimé) avec son total ; voir la section 5. L'onglet apparaît dès qu'un taux est saisi, même sans autre montant.

**Valeur acquise** (même onglet, sous la courbe) : elle compare ce que le projet devait avoir produit, ce qu'il a produit et ce qu'il a coûté, à la **date du jour**.

- **Référence** : la baseline désignée dans la fenêtre Baselines (par défaut l'initiale), dont les budgets et les fins prévues sont figés ; l'avancement et le coût réel sont ceux d'aujourd'hui. Sans baseline, c'est le planning actuel, et l'écart avec le plan d'origine ne se voit pas : capturez une baseline. Si des tâches ont été ajoutées ou supprimées depuis la baseline, un encadré le dit : le coût réel des tâches ajoutées pèse sur le CPI, le budget des tâches supprimées reste dans le BAC.
- **PV** (valeur planifiée) : le budget des tâches dont la fin prévue est atteinte (par palier : le budget d'une tâche entre dans la PV le jour de sa fin prévue). **EV** (valeur acquise) : budget de chaque tâche × son avancement (40 % de 200 = 80). **AC** : le coût réel total. La provision n'entre pas dans ces valeurs.
- **CV = EV − AC** (écart de coût), **SV = EV − PV** (écart de délai), **CPI = EV / AC**, **SPI = EV / PV**. Au-dessus de 1, c'est favorable. Comme la PV se compte par palier, le SPI est « non calculable » tant qu'aucune fin prévue n'est atteinte, et trop favorable pour une tâche commencée avant sa fin prévue ; lisez-le avec le Gantt.
- Un indice qui ne peut pas se calculer (pas de budget, pas de coût réel, rien de planifié) affiche **« non calculable »** avec la raison, jamais 0 ni l'infini.
- Voyants des indices (forme et texte, pas seulement la couleur) : « ● conforme » à partir du seuil vert, « ■ en dérive » sous le seuil rouge, « ▲ à surveiller » entre les deux. Seuils par défaut 100 % et 90 % ; modifiables dans la fenêtre du projet (groupe « Valeur acquise »), comme le **reste à faire estimé (ETC)** facultatif.
- **Prévision à terminaison** (EAC), trois hypothèses côte à côte : BAC / CPI (la dérive durera), AC + ETC (votre estimation du reste à faire ; non calculable tant qu'il n'est pas saisi), AC + BAC − EV (la dérive était exceptionnelle). VAC = BAC − EAC. En fin de projet ces indicateurs sont moins pertinents : regardez le coût réel final.
- **Diagramme CPI / SPI** : un point courant (et les points de situation en gris) ; la zone en haut à droite est celle où coût et délai sont maîtrisés.
- **Points de situation** : « Enregistrer un point de situation » garde une photo (date, libellé facultatif, référence, CPI, SPI et montants) dans le projet, 60 au plus. Rien n'est enregistré automatiquement. L'export « sans montants » en retire les montants et garde les indices.
- Le CPI et le SPI ne sont pas des montants : ils restent visibles quand les montants sont masqués. Le rapport d'état les reprend dans le bloc « Valeur acquise », avec les CPI et SPI de chaque point de situation ; ce bloc reste présent pour un projet qui n'a plus que des points (rouvert après un export sans montants). Les montants n'y figurent que si « Inclure les montants » est coché.

**Courbes PV / EV / AC** (même onglet, sous la valeur acquise) : l'évolution dans le temps des trois valeurs, par semaine ou par mois.

- La **PV** (trait continu) se calcule pour chaque période sur la **baseline de référence**, par palier comme plus haut. Sans baseline de référence, ou si elle n'a aucun budget, la section le dit et ne trace rien : capturez une baseline après avoir saisi les budgets.
- L'**EV** (ronds) et l'**AC** (carrés) ne sont connues qu'aux **points de situation** et **aujourd'hui** : OpenPilojet ne reconstitue pas le passé et n'enregistre rien tout seul. Pour suivre la courbe, enregistrez un point à chaque revue. Les marques sont reliées par un trait ; entre deux mesures, aucune valeur n'est inventée.
- L'**AC** de ces courbes est le **coût réel total** (tâches en cours comprises), comme dans les indicateurs ; la courbe des coûts, plus haut, ne compte que les tâches terminées : leurs deux « réels » diffèrent normalement.
- Un point relu d'un export « sans montants » n'a plus d'EV ni d'AC : il n'est pas tracé, et la section dit combien de points sont dans ce cas.
- « Afficher les valeurs » donne, pour chaque période, PV, EV, AC et la mesure (date et libellé du point, ou « Aujourd'hui ») ; « — » quand la période n'a pas de mesure. Les montants se masquent avec les autres.

### Tableau de bord, onglet « Charge »

Pour chaque ressource cochée et par jour, semaine ou mois : l'occupation en barres, avec un trait à 100 % de la capacité. Une surcharge est rouge et marquée ▲ ; une absence est hachurée. L'infobulle d'une barre donne la charge et la disponibilité en jours-personne ; « Afficher les valeurs » donne le tableau complet.

![Onglet Charge : occupation par semaine, surcharges en rouge marquées ▲](img/07-charge.png)

### Rapport d'état

Le bouton « Rapport d'état » ouvre un aperçu prêt à imprimer, daté du jour, avec un **voyant** écrit en toutes lettres :

| Voyant | Quand |
| --- | --- |
| ROUGE | Une tâche critique est en retard, ou la fin dépasse celle de la baseline choisie de plus de 5 jours ouvrés |
| ORANGE | Une autre tâche est en retard, ou la fin dépasse la baseline de 1 à 5 jours ouvrés |
| VERT | Aucun retard, aucune dérive |

Une case **Inclure les montants**, décochée à chaque ouverture, ajoute le bloc Budget (BAC, provision, budget total, coût réel, reste, variation du BAC avec la baseline choisie). Des cases incluent ou excluent chaque bloc : indicateurs (avancement réel et prévu à ce jour), courbe en S, tâches en retard, échéances des 14 prochains jours, jalons, tâches critiques, alertes, comparaison à une baseline et note. La note se rédige dans la fenêtre et reste dans le projet. Deux boutons : **Imprimer ou enregistrer en PDF**, et **Copier le texte** pour le coller dans un courriel.

![Rapport d'état : voyant, indicateurs, courbe en S, retards et échéances](img/08-rapport.png)

### Imprimer le Gantt

Choisissez la période (tout le planning ou du… au…), l'échelle (ajuster à la largeur de la page ou zoom actuel), l'orientation, les colonnes de la liste et la légende. Les colonnes Début, Fin et Dépendances sont proposées avec les autres, et aucun texte n'est coupé (les noms longs passent à la ligne). Avec **Ajuster**, tout le planning tient sur la largeur d'une page ; avec **Zoom actuel**, il est découpé en bandes de semaines entières (« partie 1 sur N »), chacune imprimée sur de nouvelles pages et répétant les colonnes de texte, pour que rien ne sorte de la page. L'en-tête du temps se répète sur chaque page, l'impression est en couleur mais reste lisible sans couleur (contour épais et hachures pour le chemin critique, partie réalisée rayée, colonne Catégorie, légende) : le mode noir et blanc de l'imprimante convient aussi ; le pied de page numérote les pages. Seules les lignes affichées (filtres compris) sont imprimées. Une colonne de montants n'est imprimée que si **Inclure les montants** est coché (décoché à chaque ouverture). Pour un PDF, choisissez « Enregistrer en PDF » dans la fenêtre d'impression du navigateur.

## 12. Fichiers : exporter et importer

Le fichier exporté est la copie durable de votre projet : exportez après chaque séance de travail.

### Exporter

Le choix **Exporter** de la liste **Fichier ▾** propose cinq formats ; le fichier s'appelle « nom\_du\_projet\_gantt » suivi de l'extension (accents retirés, autres caractères remplacés par « \_ »).

| Format | Contenu | Pour |
| --- | --- | --- |
| Projet OpenPilojet (.json) | Tout le projet, versions et baselines comprises | Sauvegarder, transmettre, rouvrir |
| Classeur Excel (.xlsx) | Feuilles Tâches, Ressources, Absences, Calendrier, Baselines (et Taux, avec les montants) ; en-tête figée, filtres | Analyser, partager de façon accessible |
| Tableau CSV (.csv) | Une ligne par tâche, séparateur « ; », UTF-8 | Autres outils |
| MS Project (.xml) | Tâches, jalons, hiérarchie, durées, dates, avancement, liens, contraintes, ressources, affectations, calendrier, première baseline | Échanger avec MS Project |
| Image du Gantt (.png) | La grille, période au choix, résolution normale ou double, légende, fond blanc ou du thème | Illustrer un document |

Options : **Inclure les montants** (JSON, Excel, CSV) est **décochée à chaque ouverture** : sans elle, le fichier ne contient ni budget, ni coût réel, ni provision (baselines et versions comprises), seulement la devise. Le masquage à l'écran n'y change rien : une case cochée exporte les montants. **Exporter sans noms de personnes** remplace les ressources par « Ressource 1 », « Ressource 2 »… et vide les rôles. **Protéger par mot de passe** (JSON) chiffre le fichier : 12 caractères au moins, une phrase convient très bien. Un mot de passe perdu rend le fichier irrécupérable : OpenPilojet ne le garde jamais. Dans un tableur, un texte qui commence par =, +, − ou @ est précédé d'une apostrophe pour ne jamais s'exécuter comme une formule. Avec les montants, les taux et le coût des ressources voyagent aussi : le JSON porte les profils et les lignes de taux (en centimes) ; l'Excel ajoute une colonne « Coût des ressources » aux tâches, les colonnes Profil de coût, Taux par jour, Coût prévu et Coût réel estimé à la feuille Ressources et une feuille **Taux** ; le CSV ajoute la colonne « Coût des ressources ». Sans les montants, aucune valeur de taux n'est écrite (les profils gardent leur nom). Dans un fichier **sans noms de personnes**, le taux nominatif est retiré (il désignerait une personne) et les colonnes de coût par ressource sont omises ; les profils restent, renommés « Profil 1 », « Profil 2 »… dans leur ordre (JSON et Excel), avec le lien de chaque ressource et, si les montants sont inclus, leurs lignes de taux. MS Project ne reçoit aucun montant, ni catégories, ni étiquettes, ni commentaires, ni versions, ni absences.

![Fenêtre Exporter : choix du format et options](img/16-export.png)

### Importer

**Fichier ▾** puis **Importer**, ou déposez un fichier sur la fenêtre. OpenPilojet reconnaît le contenu : projet OpenPilojet (.json, protégé ou non, y compris les fichiers de la version 2.3), MS Project (.xml), tableur (.xlsx, .csv, .tsv, .txt).

- Pour un projet, un aperçu montre nom, nombre de tâches, ressources, catégories, baselines, début et avancement moyen. Vous l'ouvrez dans un nouvel onglet, ou il remplace le projet courant (avec une confirmation de plus si celui-ci a des modifications non enregistrées).
- Un fichier invalide est refusé en entier, avec la raison (par exemple « Tâche n° 12 : identifiant invalide ») : le projet ouvert reste intact. Taille maximale : 5 Mo.
- **Fichier d'une version plus récente.** Le numéro de version d'OpenPilojet figure dans le titre de l'onglet et dans l'aide. Un fichier enregistré dans un format plus récent est refusé avec la version nécessaire (« Ce fichier est au format 5 : OpenPilojet 2.0.0 ou ultérieur est requis pour l'ouvrir. ») : téléchargez cette version. Si le fichier s'ouvre mais contient des champs que cette version ne connaît pas, l'aperçu vous prévient en évidence : ces données seront **perdues** si vous réenregistrez le projet. Au premier export (ou enregistrement dans la bibliothèque, ou sauvegarde vers la page d'accueil), OpenPilojet le rappelle et vous laisse renoncer ; l'export prend alors un nom distinct (« nom\_du\_projet\_gantt\_v3\_0\_0.json ») et la bibliothèque une nouvelle entrée, pour que l'original reste intact.
- Un **tableur** passe par un assistant en trois étapes : la feuille et la ligne d'en-tête ; l'association des colonnes, proposée automatiquement ; l'aperçu des lignes valides et des erreurs ligne par ligne. Vous choisissez d'ajouter les tâches au projet ou de les remplacer. Les colonnes « Budget » et « Coût réel » sont reconnues ; un montant illisible ou hors limite est ignoré et listé à l'étape d'aperçu. Une durée s'écrit « 5 », « 5j » ou « 5 j » ; des prédécesseurs « A; B DD+2; C FF-1 » ; des ressources « Alice 50 %; Bob ». Une colonne « N° » sert de référence aux liens s'il n'y a pas d'identifiant.
- Pour **faire créer ou modifier un projet par une IA** (à partir de notes ou après une réunion), le [guide « IA »](guide-ia-json.md) fournit deux prompts prêts à l'emploi, le format attendu et les erreurs fréquentes. Le fichier produit passe par le même contrôle qu'un import : s'il est incorrect, il est refusé en entier avec la raison.
- Depuis **MS Project**, les durées en heures sont converties à 8 heures par jour, arrondies au jour supérieur ; ce qui n'a pas d'équivalent (coûts, heures de travail, calendriers de ressources) est listé puis ignoré.

## 13. Plusieurs projets : onglets, bibliothèque, modèles, sauvegarde automatique

Jusqu'à dix projets s'ouvrent côte à côte, et ceux que vous choisissez se gardent dans ce navigateur, sur cet appareil.

**Onglets.** « + » ouvre un nouveau projet, un projet à partir d'un modèle, un fichier ou la bibliothèque ; « Nouveau » ouvre aussi un nouvel onglet. Chaque onglet garde son zoom, ses filtres, sa sélection et son historique d'annulation. Le point ● signale des modifications ni exportées ni enregistrées ; fermer un tel onglet (✕) demande confirmation. Le navigateur demande aussi confirmation avant de fermer la page s'il reste des modifications non enregistrées ; sélectionner, zoomer ou changer de thème ne comptent pas.

**Bibliothèque** (bouton « Bibliothèque », ou Ctrl + S pour enregistrer le projet courant) : projets et modèles enregistrés, 50 au plus, avec nom, date et nombre de tâches. Ouvrir, renommer, dupliquer, supprimer. Un enregistrement peut être protégé par mot de passe. La première fois, un message explique où sont les données et le risque sur un appareil partagé. Ces données disparaissent si l'on efface les données du navigateur : continuez d'exporter vos projets importants.

**Modèles.** « Enregistrer comme modèle » garde tâches, liens, durées, catégories, calendrier, étiquettes et notes, et au choix les ressources ; jamais l'avancement, les dates réelles, les commentaires, les baselines ni les versions. « Nouveau projet à partir d'un modèle » demande le modèle, un nom et une date de début ; dates imposées, contraintes et absences suivent ce nouveau début. Deux modèles sont fournis : « Projet en 5 phases » (Cadrage, Conception, Réalisation, Recette, Mise en service, jalon Livraison) et « Événement ».

**Sauvegarde automatique** (Réglages, désactivée par défaut) : une fois activée, chaque projet modifié est copié sur l'appareil 5 secondes après la dernière modification ; l'indicateur « Sauvegardé sur cet appareil à 14:32 » le confirme. La copie peut être protégée par mot de passe. Elle est effacée par un export ou un enregistrement dans la bibliothèque. Après une fermeture accidentelle, OpenPilojet propose au lancement, pour chaque projet retrouvé : le restaurer dans un onglet, l'ignorer pour cette fois, ou supprimer la copie.

## 14. Réglages, langue, thème, aide

- **Thème** : le thème est **clair** par défaut. Le bouton « Thème » passe de clair à sombre puis à système ; « Système » suit la préférence de l'ordinateur.
- **Raccourcis au survol** : en survolant un bouton, une infobulle donne son nom et son raccourci clavier (« Annuler (Ctrl + Z) »). Réglages ⚙ → « Afficher les raccourcis clavier au survol des boutons » permet de la désactiver.
- **Langue** : le bouton « English » / « Français » change aussitôt tous les libellés, messages et formats de date (« lun. 05 janv. 2026 », « Mon 05 Jan 2026 »), sans recharger ni toucher aux données. Au premier lancement, OpenPilojet suit la langue du navigateur. Changer de langue ne déplace pas les boutons des barres : chacun garde la place de son libellé le plus long.
- **Réglages** (⚙) : langue, thème, raccourcis au survol, sauvegarde automatique et sa protection par mot de passe, journal d'erreurs, espace occupé par OpenPilojet, et « Effacer toutes les données de l'application sur cet appareil » (bibliothèque, modèles, sauvegardes, journal d'erreurs, réglages ; les projets ouverts et les fichiers exportés ne sont pas touchés).
- **Journal d'erreurs** : OpenPilojet note les fichiers refusés, les mots de passe refusés, les échecs d'enregistrement sur l'appareil et les erreurs inattendues, **par leur code seulement** (jamais le contenu de vos projets ni les noms des ressources). Le journal est oublié à la fermeture de la page, sauf si vous cochez Réglages ⚙ → « Conserver le journal sur cet appareil » (30 jours et 200 lignes au plus). « Voir le journal » l'affiche dans un tableau, « Exporter le journal » télécharge un fichier `.jsonl` à joindre à un signalement, « Effacer le journal » le vide. En cas d'**erreur inattendue**, un bandeau « Erreur inattendue (réf. …). Exportez votre projet. » apparaît en haut de l'écran : exportez votre projet, puis le journal, et signalez le défaut en citant la référence. Rien n'est jamais envoyé par OpenPilojet.
- **Aide** (? ou la touche ?) : version, licence MIT, mode d'emploi en bref, raccourcis, vie privée, déclaration d'accessibilité et licence des polices intégrées.
- **Page d'accueil** : si OpenPilojet est ouvert par une page d'accueil de votre organisation, les boutons « ← Accueil » et « Sauvegarder » apparaissent pour lui remettre une copie du projet. Sans page d'accueil, ils n'existent pas.

## 15. Raccourcis clavier

Ils sont inactifs pendant la saisie dans un champ, sauf Ctrl + S. Sur Mac, Cmd remplace Ctrl.

| Touches | Action |
| --- | --- |
| ↑ / ↓ | Changer de tâche dans la liste |
| Maj + ↑ / ↓ | Étendre la sélection |
| Entrée | Ouvrir l'édition de la tâche (dans l'édition : enregistrer) |
| Échap | Fermer la fenêtre, l'édition ou l'infobulle ; abandonner un geste ; vider la recherche ; quitter le plein écran du Gantt |
| Suppr | Supprimer la sélection, ou la ligne qui a le focus s'il n'y a aucune sélection (avec confirmation qui nomme les tâches) |
| Ctrl + clic, Maj + clic | Sélection multiple |
| Ctrl + A | Sélectionner toutes les lignes affichées |
| Ctrl + Z, Ctrl + Y | Annuler, rétablir |
| Ctrl + C, Ctrl + V | Copier, coller des tâches (aussi depuis un tableur) |
| Ctrl + D | Dupliquer la tâche |
| Alt + ← / → | Date imposée un jour ouvré plus tôt ou plus tard |
| Alt + Maj + ← / → | Durée diminuée ou allongée d'un jour |
| Ctrl + Maj + → / ← | Mettre en retrait, remonter d'un niveau |
| Ctrl + S | Enregistrer dans la bibliothèque |
| / | Aller au champ de recherche ; Entrée et Maj + Entrée passent d'un résultat à l'autre |
| + / −, Ctrl + molette | Zoomer, dézoomer |
| ? | Ouvrir l'aide |
| ← / → sur la courbe en S | Parcourir les périodes |

## 16. Accessibilité, vie privée et sécurité

**Accessibilité.** OpenPilojet vise le niveau AA des WCAG 2.1 et le RGAA 4.1. Tout ce qui se fait à la souris se fait au clavier ; le focus est toujours visible ; statuts, criticité, conflits et voyants sont écrits en texte et jamais signalés par la seule couleur ; chaque barre porte un nom complet pour les lecteurs d'écran ; la courbe en S et la charge ont un tableau de valeurs ; les animations s'arrêtent si le système demande moins de mouvement ; la page s'utilise sur 360 pixels de large et avec un zoom de 200 %. Les contrôles automatiques (axe-core) ne relèvent aucun défaut sur l'écran principal et chaque fenêtre, mais aucun audit RGAA complet ni essai avec des utilisateurs de technologies d'assistance n'a encore eu lieu : l'application est déclarée partiellement conforme. L'image PNG n'est pas accessible : pour un partage accessible, préférez le classeur ou le rapport d'état.

**Vie privée.** OpenPilojet n'envoie rien : aucune connexion, aucun cookie, aucun traceur, aucune police ni image externe. Vos projets restent dans l'onglet tant que vous ne les exportez pas ; sur l'appareil ne sont gardés que les réglages, et la bibliothèque ou la sauvegarde automatique si vous les utilisez. Un fichier exporté contient tout le projet, noms des ressources, commentaires et versions compris : protégez-le par un mot de passe, rangez-le dans un espace sûr, ou exportez-le sans noms de personnes. Pour tout effacer : Réglages, « Effacer toutes les données », puis supprimez vos fichiers exportés. Les montants et les taux ne quittent l'application que si vous cochez « Inclure les montants » ; un export « sans noms de personnes » ne contient aucun taux nominatif.

**Sécurité.** Un fichier reçu d'un tiers ne peut pas exécuter de code : tout ce qu'il contient s'affiche comme du texte, chaque champ est contrôlé avant l'ouverture, et le fichier est refusé en entier au moindre défaut. Le chiffrement par mot de passe utilise AES-256-GCM avec une clé dérivée par PBKDF2 (600 000 itérations) ; un mauvais mot de passe et un fichier altéré donnent le même message, « Mot de passe incorrect ou fichier altéré. ». Une faille se signale en privé, par l'onglet Security du dépôt GitHub du projet.

## 17. Limites et questions fréquentes

| Élément | Maximum |
| --- | --- |
| Tâches, jalons et récapitulatives | 1 000 |
| Niveaux de récapitulatives | 5 |
| Ressources, catégories | 100 chacune |
| Liens d'une tâche, affectations d'une tâche | 50, 10 |
| Étiquettes d'une tâche, du projet | 10, 200 |
| Commentaires d'une tâche, absences d'une ressource | 50, 100 |
| Baselines (dont affichées par vue), versions | 10 (3), 10 |
| Points de situation | 60 |
| Profils de coût ; lignes de taux d'un profil ou d'une ressource | 50 ; 10 |
| Taux par jour ouvré | 0 à 1 000 000,00 |
| Onglets ouverts, entrées de bibliothèque | 10, 50 |
| Fichier importé, lignes de tableur | 5 Mo, 1 000 |

Quand une limite est atteinte, l'action est refusée avec un message qui la nomme.

**Pourquoi ma tâche ne commence-t-elle pas à la date voulue ?** Elle suit ses liens, sa contrainte « ne pas commencer avant » et, selon la gestion de la charge, la disponibilité de ses ressources. Sa ligne et son édition indiquent un décalage dû aux ressources. Pour fixer une date, utilisez la date imposée.

**Pourquoi la fin du projet a-t-elle reculé ?** En nivellement automatique, une surcharge repousse les tâches. Passez en « Lissage dans la marge » pour garder la fin et arbitrer vous-même avec « Résoudre… ».

**Pourquoi un conflit reste-t-il en lissage ?** La tâche n'a pas assez de marge pour être décalée sans retarder la fin. « Résoudre… » propose de réaffecter, d'arbitrer l'ordre ou de passer en nivellement automatique.

**J'ai fermé l'onglet sans exporter.** Sans sauvegarde automatique ni enregistrement dans la bibliothèque, le travail est perdu : activez la sauvegarde automatique dans les Réglages pour l'éviter.

**Mon fichier est refusé à l'import.** Le message nomme la tâche et le champ en cause ; corrigez-le dans le fichier ou dans l'outil d'origine. Le projet ouvert n'a pas été modifié.

**J'ai oublié le mot de passe d'un fichier.** Il n'existe aucun moyen de le retrouver : OpenPilojet ne le conserve pas. Rouvrez une copie non protégée si vous en avez une.

**Les gestes ne fonctionnent pas sur la grille.** Ils sont désactivés en vue mois : zoomez au-delà de 60 %.
