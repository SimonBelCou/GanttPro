# Journal des changements

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/). Chaque entrée renvoie à la pull request qui l'a
livrée. Numérotation [SemVer](https://semver.org/lang/fr/) : majeur = format de fichier incompatible, mineur =
fonctionnalité, correctif = correction. Le numéro vient du fichier `VERSION` ; une version publiée a une section
« ## [X.Y.Z] - AAAA-MM-JJ », dont le texte devient les notes de la release GitHub (CLAUDE.md §13.6 bis).
`python3 tools/build.py --check` vérifie que la première section datée porte le numéro de `VERSION`.

À chaque modification : ajouter une ligne sous « Non publié » dans la même pull request (CLAUDE.md §13.6).

## Non publié

## [1.0.1] - 2026-12-10

### Nouveau nom : OpenPilojet
- **GanttPro s'appelle désormais OpenPilojet** : l'ancien nom est celui d'un logiciel commercial du même domaine. Le
  fichier à ouvrir devient `OpenPilojet.html`.
- **Rien à refaire** : les projets enregistrés par la 1.0.0 s'ouvrent comme avant. Les réglages, la bibliothèque et la
  sauvegarde automatique gardés par le navigateur sont conservés, car leurs clés (`ganttpro.…`) ne changent pas.
- Le bouton du nom de projet, en haut, est un peu plus court (13,75 rem au lieu de 18) : avec le nouveau nom, la barre
  passait sur deux lignes vers 1280 px de large. Test dans `tests/test_v3_recette.py`.
- Le journal d'erreurs exporté s'appelle `openpilojet_journal_AAAAMMJJ.jsonl`.

### Ménage
- `docs/reprise-budget.md` supprimé : note de reprise d'un chantier terminé ; ses décisions et idées gardées sont dans
  Specs A.8 (ligne 19) et C.1. Sept textes inutilisés retirés de l'interface.
- Fiches de recette : tableau de l'index réparé, **Importer** indiqué dans **Fichier ▾** ; format de fichier 4 dans
  `Architecture.md`.

## [1.0.0] - 2026-12-10

### En bref
Première version publiée de GanttPro : un éditeur de diagramme de Gantt en **un seul fichier**, `GanttPro.html`. Il
s'ouvre dans un navigateur, sans installation, sans compte et sans connexion ; les projets restent sur l'appareil.

- **Planifier** : tâches, jalons et récapitulatives, liens, calendrier et jours fériés, chemin critique.
- **Ressources** : charge, absences, lissage ou nivellement, propositions pour résoudre les conflits.
- **Suivre** : avancement, baselines, tableau de bord, rapport d'état, budget, taux de ressource et valeur acquise.
- **Échanger** : Excel, CSV, MS Project (XML), image, PDF par l'impression ; fichiers protégeables par mot de passe.
- Français et anglais, thèmes clair et sombre, usage au clavier.

**Limites connues** : pas encore essayé sur un vrai Safari ni sur iPad ; l'audit d'accessibilité RGAA n'est pas fait ;
le téléphone est hors périmètre. Vos retours sont les bienvenus dans les
[issues](https://github.com/SimonBelCou/GanttPro/issues), sans y joindre de projet réel ni de nom de personne.

Le détail technique des changements suit.

### Version 1.0.0 et décisions du 9 décembre 2026
- **Premier numéro publié : 1.0.0** (au lieu de 3.0.0) ; format de fichier toujours 4. Un fichier d'un format plus récent
  demande la version majeure suivante, calculée depuis la version courante (format 5 → GanttPro 2.0.0). Fiches de
  recette et fichier d'essai mis à jour ; test de `tests/core/fichiers.test.mjs` sans numéro écrit en dur.
- Décisions consignées dans les Specs (C.1) : journalisation pseudonymisée (question close), périmètre de la 1.0 (Safari,
  appareils Apple et audit RGAA restent en l'état), budget et risques dans des espaces séparés après la 1.0, quatre
  décisions de l'assistant confirmées.

### Captures d'écran et rapport d'état (10 décembre 2026)
- **Rapport d'état lisible** (EF-88) : le titre du projet chevauchait la ligne « Voyant » et la note sous « Inclure les
  montants » était écrasée en colonne (largeur nulle dans une fenêtre large). Test sur 16 fenêtres
  (`tests/test_v3_recette.py`), fiche `docs/recettes/rapport-entete.md`.
- **Captures du guide refaites** avec les barres actuelles, sur un projet fictif : `python3 tools/captures.py` les
  reproduit.
- **Commentaires de rôle** : 59 fonctions du moteur et 314 de l'interface qui n'en avaient pas. Aucun changement de code.

### Sécurité
- **Test de restauration du PCA réussi** (9 décembre 2026) : procédure et contrôle corrigés dans `PCA.md`.
- `tools/build.py` : extraction des balises insensible à la casse, comme le comptage (fin de l'alerte CodeQL
  `py/bad-tag-filter`).
- **Alertes CodeQL corrigées** (veille du 9 décembre 2026) : `tools/build.py` compte les balises `<script>` et `<style>`
  sans tenir compte de la casse (un `<SCRIPT src=…>` ajouté au gabarit passait le contrôle ; test dans
  `tests/test_build.py`) ; `tools/lint.mjs` lit aussi un `<SCRIPT>` (nouveau `tests/test_lint.mjs`, en CI) ;
  `tools/dependances.mjs` lit `Architecture.md` sans contrôle préalable d'existence ; faux positif de
  `51-disclosure.js` levé en écrivant `getElementById` en clair.
- `requirements-dev.txt` : `pyee` et `typing_extensions`, épinglés par erreur (Playwright 1.65.3 ne les requiert pas),
  sont retirés ; la PR Dependabot qui montait `pyee` en version majeure devient sans objet.

### Outils et CI
- **Audit des dépendances Python** : `requirements-dev.txt` déclare Playwright et ses dépendances en versions exactes ;
  la CI les installe par `pip install -r requirements-dev.txt` et lance `pip-audit --strict`. Dependabot suit aussi
  npm et pip, avec 7 jours de carence pour les mises à jour de version. Essai de Semgrep : aucune remarque sur le code ;
  **CodeQL** retenu pour l'analyse de sécurité du code en CI (`codeql.yml` : JavaScript, Python, workflows), résultats
  dans l'onglet Security.
- **Test instable sous Firefox** : `tests/test_v3.py` attend le message de la CSP de la requête bloquée avant de vider la
  liste des violations attendues (il arrivait parfois trop tard et faisait échouer le parcours) ; le signalement est vérifié.
- **Documents** : le guide IA demandait encore le format de fichier 3 ; il demande le format 4 qu'écrit GanttPro, et un
  test le vérifie (`tests/core/fichiers.test.mjs`). `SECURITY.md` et `docs/reprise-budget.md` à jour (audits, CodeQL).
- **ESLint, `package.json` et lockfile, plafond de 1 Mo** : les outils Node (eslint 10.16.0, @eslint/js 10.0.1,
  globals 17.15.0, axe-core 4.14.1, acorn 8.19.0) sont déclarés en versions exactes dans `package.json` et verrouillés
  par `package-lock.json` ; la CI les installe par `npm ci --ignore-scripts`, lance `npm audit --audit-level=high` et
  `npm run lint` (ESLint sur les outils et tests, puis sur le script assemblé avec `tools/lint.mjs`, qui rapporte chaque
  remarque au fichier de `src/`). Neuf remarques corrigées dans `src/` (paramètres et fonction inutilisés, affectations
  sans effet, caractères invisibles écrits en échappements) et sept dans les tests et outils (clés en double, espaces, paramètre inutilisé). Le build
  refuse un `GanttPro.html` de plus de 1 Mo (test dans `tests/test_build.py`). Le workflow de publication passe à Node 26.
- **Ménage du 8 décembre 2026** : documents remis à jour après les fusions du jour (état du chantier dans
  `docs/reprise-budget.md`, écarts 3 et 10 de Specs C.2, commandes de test Firefox et WebKit alignées sur la CI dans
  `CLAUDE.md` et `README.md`, branches remplacées par leurs numéros de PR) ; branches et copies de travail fusionnées supprimées.
- **CI en Node 26 (LTS « Lithium »)** au lieu de Node 22, alignée sur le poste du propriétaire du produit ; outils de test
  mis à jour : **Playwright 1.65.3** (au lieu de 1.64.1) et **axe-core 4.14.1** (au lieu de 4.14.0), en CI et dans les
  commandes de `CLAUDE.md`, `README.md` et `PCA.md`. Veille du 8 décembre 2026.
- **Clic perdu après un glisser sous WebKit** (révélé par WebKit de Playwright 1.65.3) : le premier clic sur une tâche
  juste après un glisser sur le Gantt était ignoré, car le filtre du clic de fin de geste n'était levé que par un délai
  que ce moteur exécute trop tard. Un nouvel appui lève désormais ce filtre. Test : `tests/test_v3_clic_change.py`.

### Corrections
- **Clic perdu sous Safari / WebKit** : après la saisie d'un champ (date de début du projet), le premier clic sur un
  bouton de la barre d'outils (thème, langue, liens) n'était pas pris en compte, car `render()` réécrivait le
  texte du bouton entre l'appui et le relâchement. `setText()` n'écrit un texte que s'il change. Test :
  `tests/test_v3_clic_change.py` (échouait sous WebKit avant la correction). Révélé par le job WebKit.
  Limite restante : un bouton que la saisie déplace (alertes ajoutées au-dessus) peut encore ignorer le premier clic (PCA).
- **Journal muet sous Safari / WebKit** : GanttPro ouvert depuis un fichier ne signalait pas les erreurs imprévues que le
  navigateur masque (« Script error. »). Elles sont notées `app.unexpected`, sans type ni origine, avec le bandeau
  (RG-63). Tests : `tests/test_v3_journal.py` ; fiche `docs/recettes/webkit-02-erreur-masquee.md`.

### Ergonomie de l'écran principal (PR #33)
- **Légende fixée en bas de la fenêtre** (EF-155, A.9) : toujours visible et dépliée dans la vue normale, la liste et le
  Gantt prennent la hauteur restante ; défilement interne d'une légende ou d'une liste d'alertes longue ; repliable par son
  titre en plein écran du Gantt (`aria-expanded`). En CSS seul à partir de 901 × 560 px ; flux ordinaire en dessous (EX-04).
  Titre « Légende » visible aussi dans la vue normale, pour repérer la zone (remarque de recette, A.9 ligne 7).
  Corrections des revues du 8 décembre 2026 (A.9 ligne 5) : légende nommée par son titre, valeur de la barre à jour
  après un redimensionnement, focus conservé, repli `100vh`, traductions inutilisées retirées.
  `applyPlannerHeight` et `schedulePlannerHeight` retirés de `66-layout.js`. Fichier d'essai `legende-nombreuses-ressources.json`.
- **Trois barres par thème** (EF-156, A.9 ligne 4) : barre du projet (historique, « Fichier ▾ », préférences), barre des
  commandes (Créer, Projet, Suivi, Charge), barre « Affichage » (recherche, liens, montants, zoom, liste et « Colonnes ▾ »,
  plein écran). Groupes `role="group"` nommés (FR/EN), plus de `nav` de commandes ; listes dépliantes au motif
  « disclosure » (nouveau module `src/js/ui/51-disclosure.js`). Libellés de création raccourcis (« + Tâche »).
- **Changer de langue ne déplace pas les boutons** (EF-158, A.9 ligne 8, écart de recette du 8 décembre 2026) : chaque
  libellé des barres réserve la largeur de sa traduction la plus longue, mesurée dans la page (nouveau module
  `src/js/ui/53-labelwidth.js`, `I18n.tIn()`), au lancement et au changement de langue seulement.
- **Écran étroit : le doigt ou la molette sur la liste et le Gantt fait défiler la page** (EF-161, A.9 ligne 10, écart de
  recette du 8 décembre 2026, défaut déjà présent sur `main`) : sous 901 px, le relais vertical vers la page n'est plus
  bloqué (`overscroll-behavior-y: auto`) ; le défilement horizontal reste contenu. Sur écran tactile étroit, le Gantt n'est
  plus écrasé dans une colonne de 24 px : la barre élargie pour le doigt ne vaut qu'à partir de 901 px. CSS seul ; tests
  Chromium et Firefox.
- **Une fenêtre ouverte défile seule** (EF-159, A.9 ligne 9, écart de recette du 8 décembre 2026, défaut déjà présent
  sur `main`) : tant qu'une fenêtre modale est ouverte, la page derrière ne défile plus, ni à la molette ni au doigt ;
  le corps de la fenêtre défile seul (`overscroll-behavior: contain`). CSS seul ; test sur 13 fenêtres, Chromium et Firefox.
- **Hauteur réglable entre le planning et la légende** (EF-157, A.9 ligne 6, décision E7) : barre horizontale à faire
  glisser, au clavier par les flèches haut et bas, double-clic ou Début pour la hauteur automatique ; planning d'au moins
  200 px, légende d'au moins une ligne ; réglage de la session, non enregistré. Le plafond automatique de la légende
  (9 rem) est retiré. Code de glisser commun aux deux séparateurs (`bindSeparator`, `66-layout.js`), un réglage par
  image pendant un glisser ou un redimensionnement ; valeur annoncée avec son unité (`aria-valuetext`) sur les deux séparateurs.
- Corrections des revues accessibilité et écoconception : légende et alertes ne sont un arrêt de tabulation que si elles
  débordent, liste d'alertes nommée, panneaux dépliants dans le flux sur écran étroit, nom du projet abrégé (complet au survol).
### Corps de fenêtre atteignable au clavier quand il déborde
- **EF-160** (RGAA 12.13, WCAG 2.1.1) : quand le corps d'une fenêtre déborde (fort zoom, petit écran, long message), il
  devient un arrêt de tabulation annoncé comme une région nommée par le titre de la fenêtre, et défile au clavier. Corrige
  la règle axe `scrollable-region-focusable` sur `Dialog.message` et les fenêtres dont le corps ne contient que du texte
  (Chromium avant 130, Safari). Défaut relevé par la revue `accessibilite-check` de la PR #33.
- `Dialog.watchScrollStop` (`src/js/ui/30-dialog.js`) ; test dans `tests/test_v3.py` (message long à 400 % de zoom,
  contrôlé par axe, sous Chromium et Firefox) ; fichier d'essai `tests/fixtures/refus-boucle-longue.json` ; fiche
  `docs/recettes/fenetres-02-corps-long-clavier.md`.

### Journal local d'erreurs (PR #31)
- **EF-152, RG-60 à RG-64** : journal d'erreurs pseudonymisé (refus `imp.*`, `pwd.*`, `store.*`, `calc.error`, erreur
  imprévue `app.unexpected`), tenu en mémoire et conservé sur l'appareil seulement sur option (désactivée par défaut,
  30 jours et 200 lignes). Bandeau non bloquant « Erreur inattendue (réf. …) » avec « Exporter le journal » ; section
  « Journal d'erreurs » des Réglages (voir, exporter en `.jsonl`, effacer) ; « Effacer toutes les données » l'efface aussi.
  Décisions J1 à J6 du 3 novembre 2026 (annexe C.1) ; écart C.2 n° 1 clos.
- Les `catch` qui transformaient toute exception en `imp.unreadable`, `exp.failed` ou `calc.error` distinguent le refus
  attendu de l'erreur imprévue (`Journal.failure`, `Journal.calc`) ; le message affiché ne change pas.
- Nouveaux modules `src/js/core/55-errlog.js` et `src/js/ui/15-errlog.js` ; tests `tests/core/journal.test.mjs` (10) et
  `tests/test_v3_journal.py` (40, ajouté à la CI, sous Chromium et sous Firefox) ; fichier d'essai `tests/fixtures/journal-import-refuse.json` ;
  fiches de recette `docs/recettes/journal-*.md` (trois fiches, index `docs/recettes/README.md`).
- Revues `accessibilite-check` et `eco-check` appliquées : zone d'alerte créée vide au lancement (RGAA 7.5), bandeau placé
  dans la fenêtre ouverte et focus rendu à sa fermeture (RGAA 12.8), identifiants techniques du tableau en `lang="en"`
  (RGAA 8.7), région nommée par sa légende ; pas de réécriture du journal au lancement s'il n'a pas changé, erreur
  identique répétée dans la minute non dupliquée (GR491_Backend_4). Non retenus : écritures regroupées par minuterie (200
  lignes au plus ; une ligne perdue à la fermeture serait pire) et pagination du tableau (fenêtre ouverte à la demande).

### Versionnement (premier numéro publié : 1.0.0, format de fichier 4)
- Fichier `VERSION` (1.0.0), source unique du numéro, injecté par `tools/build.py` : titre de la page, balise
  `<meta name="generator">`, aide, pied du rapport d'état et champ informatif `app` de tout projet écrit (EF-153).
- Format de fichier **4** (il réunit les champs du budget A, B et C) ; formats 3 et antérieurs lus ; un format supérieur
  est refusé avec la version requise (« format 5 : GanttPro 2.0.0 ou ultérieur requis », RG-65). Nouveau texte du code
  d'erreur `imp.newer`.
- Garde-fou des champs inconnus (EF-154) : avertissement dans l'aperçu de l'import, confirmation au premier export JSON
  ou enregistrement, nom de fichier distinct, nouvelle entrée de bibliothèque ; indicateur conservé par la sauvegarde
  automatique. Fichier d'essai `tests/fixtures/champs-inconnus-version-recente.json`.
- `tools/version.py` (concordance VERSION / CHANGELOG, notes de publication, contrôle d'étiquette), contrôlé par
  `build.py --check` et `tests/test_build.py`. Workflows `release.yml` (release par étiquette `v*`, avec
  `GanttPro.html.sha256`) et `etiquette.yml` (étiquette posée à la main, jamais automatiquement) (EX-42).
- Décisions V1 à V9 du 3 novembre 2026 au journal C.1 ; A.8 ligne 8 close. Procédure de publication : CLAUDE.md §13.6 bis ;
  retour à une release précédente : PCA.md, procédure F.
- Recette : quatre fiches courtes dans `docs/recettes/` (version affichée, fichier trop récent, garde-fou des champs
  inconnus, publication), à la place du parcours de `docs/recette-manuelle.md` ; fichier d'essai `refus-format-trop-recent.json`.

### Tests
- **Fuseaux horaires et changements d'heure** : `tests/core/fuseaux.test.mjs` (6 tests) et une étape de CI qui lance toute la suite
  du moteur sous 5 fuseaux (UTC, Europe/Paris, America/New_York, Pacific/Kiritimati, Pacific/Pago_Pago). Aucun défaut du
  moteur trouvé ; aucun changement de code livré.

### Documentation et organisation
- **Recette « Safari » sans Mac** : `tools/recette_webkit.py` ouvre GanttPro dans le WebKit de Playwright et fournit
  le fichier d'essai à « Importer » (ce WebKit n'a pas de sélecteur de fichiers). Fiche WebKit 1 validée ainsi.
- **Smartphone hors périmètre pour le moment** (décision du propriétaire du produit du 8 décembre 2026, journal C.1) :
  GanttPro vise l'ordinateur et la tablette (EX-16) ; sur téléphone, consultation seulement. README (compatibilité) mis à
  jour ; aucun changement de code.
- **Premier test de restauration du PCA** (contrôle sur clone neuf, Windows) et **mesure d'EX-15 sans `PERF_FACTOR`** : résultats, écarts et corrections proposées dans `PCA.md` §5 ; ligne n° 5 de l'annexe C.2 mise à jour. Aucun code ni seuil modifié.
- **Plan d'audit RGAA 4.1** (`docs/plan-audit-rgaa.md`, EX-05, écart C.2 n° 4) : périmètre et échantillon de 24 écrans avec
  fichiers d'essai, méthode par thématique (axe-core / manuel / non applicable), protocole manuel (NVDA, clavier, zoom,
  contraste…), points de vigilance, grille de résultats, format de la déclaration, rôles et durée. Aucun audit réalisé ;
  aucun changement de code.
- Recette manuelle **par petits paquets** : une fiche courte par pull request dans `docs/recettes/` (10 étapes et
  15 minutes au plus), index des fiches dans `docs/recette-manuelle.md` (`CLAUDE.md` §13.6, point 7).
- `CLAUDE.md` remplacé par le texte générique de développement (§0 à §12), avec les spécificités de GanttPro au §13.
- Nouveaux documents : `Specs_fonctionnelles.md` (source unique des spécifications, copie du cahier des charges avec
  une annexe C : journal des arbitrages et écarts connus), `Architecture.md`, `PCA.md`, `docs/veille-securite.md` et ce
  journal.
- `README.md` et `SECURITY.md` alignés (documents, protection de `main`, journalisation).
- **Dépendances entre fonctions** : nouvel outil `tools/dependances.mjs` (acorn, outil de développement) qui écrit les lignes
  « Appelle / Appelée par » dans les commentaires des 576 fonctions et modules, et génère le graphe d'`Architecture.md` ;
  contrôlé en CI (`--check`) ; 9 tests (`tests/test_dependances.mjs`). Seuls des commentaires changent dans le code
  (suite des lexèmes identique avant et après, vérifiée sur les 51 fichiers) ; `GanttPro.html` grossit d'environ 68 Ko.
- **Numérique responsable** : règles d'écoconception et d'accessibilité de l'INR (`skill-nr` 1.0.0, CC BY-SA 4.0) copiées
  dans `.claude/regles-nr/` et importées par `CLAUDE.md` §13.10 ; sous-agents de revue `eco-check` et
  `accessibilite-check` dans `.claude/agents/`. Aucun changement de code.
- `Specs_fonctionnelles.md` : exigences détaillées EF-131 à EF-146 (valeur acquise de l'étape B en 5.23, colonnes de la
  liste en 5.24), écrites d'après le code, jusque-là décrites seulement par EX-39 et EX-40. Aucun changement de code.

### Budget, fin de l'étape B : courbes PV / EV / AC (PR #30)
- Onglet Budget, section « Courbes PV / EV / AC » : PV continue par période sur la baseline de référence, EV (ronds) et AC
  (carrés) aux seuls points de situation et à aujourd'hui, légende par forme et texte, tableau des valeurs, raison
  affichée sans baseline de référence (EF-151, RG-59, R-101, décisions B1 et B2 du 3 novembre 2026). Moteur
  `Evm.curves` ; `sCurveChart`, `curveLegend` et `curveTable` deviennent paramétrables (séries, identifiants).
- Corrigé : le bloc « Valeur acquise » du rapport d'état disparaissait pour un projet qui n'a que des points de situation
  (après un export sans montants) ; il reste et liste les CPI et SPI des points (décision X2, A.8 ligne 16).
- Recette : fiches `docs/recettes/courbes-pv-ev-ac.md` et `docs/recettes/rapport-valeur-acquise-points-seuls.md`, fichier d'essai `tests/fixtures/valeur-acquise-courbes.json`.
- Revues `eco-check` et `accessibilite-check` : grille bornée au projet (un point ancien ne l'allonge plus), calcul de la
  valeur acquise partagé, vert de l'EV assombri à #148f68 (3:1, RGAA 3.3), cadres et boutons « Afficher les valeurs »
  nommés par leur courbe, formes de la légende visibles en couleurs forcées.

### Performances
- **Regroupement de 1 000 tâches sous 100 ms (EX-25, décision X1 du 3 novembre 2026)** : liste et Gantt construits sans le
  coût générique de `h()`, textes répétés calculés une fois par affichage, index `Map` dans `View.group`. Affichage identique
  (DOM comparé à l'octet près). Test sans `PERF_FACTOR`, 7 passages : avant 77 à 153 ms (médiane 82, 2 dépassements),
  après 63 à 86 ms (médiane 67, aucun). Nouveau test : regroupements par catégorie et par ressource conformes à RG-27.

### Budget, étape C (PR #14, recette par fiches `docs/recettes/` (Taux 1 à 15, Fenêtres 1) faite le 7 décembre 2026)
- Profils de coût et taux datés des ressources (par jour ouvré), coût des ressources par tâche, par ressource et face au
  budget saisi, signalement des ressources sans taux, exports avec ou sans taux (EF-147 à EF-150, RG-54 à RG-58, R-92 à R-100).
  Nouveau module `src/js/core/46-rates.js`, fenêtre `src/js/ui/71-rates.js`. Nouveaux codes d'erreur : `imp.dupProfile`,
  `imp.unknownProfile`, `rule.rateOrder`.
- Correctif de mise en page : texte des tuiles de l'onglet Budget un peu plus petit (8,5 cqi au lieu de 9,5), pour que le plus grand
  montant garde environ 9 % de marge. Le contrôle EX-04 échouait en CI (marge de 2 % seulement, police de repli différente).
- Correctif de l'outil `tools/build.py` : sous Windows, il écrivait les en-têtes de fichiers avec « \ » et le fichier en
  fins de ligne CRLF, si bien que `--check` échouait sur toute branche. En-têtes en « / » et fichier en LF sur tout poste ;
  nouveau test `tests/test_build.py`, lancé en CI. Le contenu de `GanttPro.html` ne change pas.
- Revues `eco-check` et `accessibilite-check` (CLAUDE.md §13.10) : écoconception conforme ; message d'erreur du nom de
  profil désormais restitué aux lecteurs d'écran (`role="alert"`, RGAA 11.10). Exigences détaillées EF-147 à EF-150
  écrites (Specs_fonctionnelles.md, 5.22). Veille sécurité du jour dans `docs/veille-securite.md`.
- Correctifs relevés en recette (fiches Taux 1 et 2, 7 décembre 2026), chacun avec son test :
  - la fiche d'une ressource sans tâche affichait « null » sous la charge totale (défaut antérieur à l'étape C) ;
  - dans le diagramme CPI / SPI, le titre « SPI » chevauchait la graduation « 2,0 » ;
  - les fenêtres larges (Ressources avec les colonnes de taux) restaient à 900 px et défilaient en entier, croix de
    fermeture comprise : elles s'élargissent désormais selon leur contenu jusqu'à la largeur de l'écran, seul le corps
    défile en largeur et l'en-tête (titre, croix) reste en haut.
- Demandes relevées en recette (fiches Taux 2 et 4, 7 décembre 2026) :
  - Ctrl + Z et Ctrl + Y marchent dans les fenêtres qui modifient le projet (Ressources, Profils de coût, fiche d'une
    ressource, Catégories, Étiquettes, Baselines, Colonnes, Versions, Tableau de bord, Rapport), qui se redessinent sans se fermer ;
    sans effet sous une confirmation ou dans une fenêtre à brouillon. Les annonces faites pendant qu'une fenêtre est
    ouverte passent par une région propre à la fenêtre (celle de la page est inerte) ;
  - la fenêtre ne défile plus du tout : seul son corps défile, dans les deux sens, et la croix reste en haut à droite.
- Correctif relevé en recette (fiche Taux 7, 7 décembre 2026) : sur grand écran, les longs paragraphes élargissaient les
  fenêtres larges à tout l'écran et la courbe en S devenait démesurée ; seuls les tableaux élargissent désormais une fenêtre.
  Ce correctif réduisait les graphiques à 150 px de haut (recette Taux 10) : graphiques et listes en sont exclus.
- Précision relevée en recette (fiche Taux 8, 7 décembre 2026) : dans le tableau « Coût des ressources » de l'onglet Budget,
  une ressource valorisée en partie porte « (partiel) » sur son coût (« (sans taux) » si rien n'est valorisé), le total aussi.
- Correctif relevé en recette (fiche Taux 13, 7 décembre 2026, Firefox) : après la suppression d'un profil, le focus partait sur
  le nom du profil restant au lieu de « Ajouter un profil » ; il est replacé après le rendu suivant (`focusSettled()`).

### Outillage et CI
- **Sélection au focus corrigée sous Firefox** : le premier clic dans un champ de texte (fiche de tâche ouverte,
  champ cliqué) garde tout le texte sélectionné, et le premier caractère tapé le remplace. Firefox posait le curseur
  à l'endroit cliqué dès l'appui ; `src/js/ui/99-main.js` resélectionne au relâchement si la sélection est vide (un
  glisser partiel est respecté). Les 2 contrôles « saisie » de `tests/test_v3_budget.py` passent désormais sous
  Firefox. La CI lance aussi `tests/test_v3_budget.py` dans le job `firefox` et plafonne la durée des jobs
  (`timeout-minutes` : 25 pour `verifier`, 15 pour `firefox`). Recette : `docs/recettes/saisie-01-selection-firefox.md`.
  Le contrôle « écran 1900 px » de la suite du budget tolère 930 px pour la fenêtre (900 px pour la courbe en S) :
  sa largeur suit les polices du système (908 px sous Firefox Linux).
- **Firefox en CI** : nouveau job `firefox` (bloquant) qui lance `tests/test_v3.py` et `tests/test_v3_espace.py`
  sous Firefox, contrôles axe compris, sans mesures de temps (décisions O4 et O5, Specs annexe C). Variable `BROWSER`
  dans les tests ; sous Firefox, le copier-coller passe par de vrais Ctrl + C / Ctrl + V (Firefox ignore le
  `clipboardData` d'un `ClipboardEvent` simulé) et les messages « Content-Security-Policy » sont reconnus comme
  violations CSP. Aucun défaut de GanttPro constaté sous Firefox.
- **WebKit en CI** : nouveau job `webkit` (bloquant), même périmètre que Firefox (`test_v3_budget` compris) (décision O6, Specs annexe C) ;
  `BROWSER=webkit` dans les tests. Le texte copié est lu par un espion de `clipboard.writeText` ; deux messages
  de console propres à WebKit sont tolérés (feuille interne des `<select>` sous CSP stricte, image `x` des charges XSS).
  WebKit de Playwright n'est pas Safari : la recette G15 reste nécessaire. Il s'appuie sur le correctif du clic perdu après
  une saisie (voir « Corrections »).
- **Actions GitHub épinglées** sur le SHA complet du commit de leur étiquette, version en commentaire (`checkout` v7.0.1,
  `setup-python` v7.1.0, `setup-node` v7.1.0, `gitleaks-action` v3.0.0) : une étiquette déplacée ne peut plus changer le
  code exécuté par la CI. Aucun changement de version ; Dependabot continue de proposer les mises à jour.
- **Playwright épinglé** en 1.64.1 dans la CI et dans les commandes de `CLAUDE.md`, `README.md` et `PCA.md`.
- **Fins de ligne LF** imposées par un nouveau `.gitattributes` : sous Windows avec `core.autocrlf=true`,
  `node tools/dependances.mjs --check` et deux tests de `tests/core/fichiers.test.mjs` échouaient (fichiers extraits en
  CRLF). Le dépôt était déjà entièrement en LF : la renormalisation ne change aucun fichier, `GanttPro.html` est identique.

### Budget, étape C : corrections des revues numérique responsable (après la PR #14)
- Boutons à bascule (« Masquer les montants », « Liens », « Plein écran du Gantt ») : l'état enfoncé se voit (fond plein et
  ombre intérieure), et plus seulement pour les lecteurs d'écran (recette du 7 décembre 2026, fiche Montants masqués).
- Accessibilité : erreur de la fenêtre Ressources restituée aux lecteurs d'écran (`role="alert"`, RGAA 11.10) ; chaque
  carte de la fenêtre « Profils de coût » a un titre `h3` qui la nomme (RGAA 9.1) ; le champ de taux a une étiquette
  visible « Taux par jour (€) » contenue dans son nom accessible (RGAA 11.2, WCAG 2.5.3).
- Fiche d'une ressource : une affectation sans aucun jour avec taux affiche « sans taux » seul, plus `0,00 € (sans taux)`
  (RG-57, CLAUDE.md §11) ; un coût partiel garde son montant suivi de « (sans taux) ».
- Écoconception (GR491_Backend_4) : le classeur Excel ne calcule plus deux fois le coût des ressources ; la fiche d'une
  ressource indexe ses lignes de taux une seule fois (nouvelle fonction `Rates.ofResource`). Résultats inchangés.
- Export « sans noms de personnes » (décision du 3 novembre 2026, RG-58) : les profils de coût sont renommés « Profil 1 »,
  « Profil 2 »… dans leur ordre, en JSON comme en Excel, avec le lien ressource → profil et leurs lignes de taux (si les
  montants sont inclus). Aide sous le nom d'un profil : « Intitulé de fonction (ex. Chef de projet), jamais le nom d'une
  personne ».
- Montants masqués (décision du 3 novembre 2026, EF-125) : un champ de montant (budget et coût réel de la fiche, provision
  et ETC du projet, taux) n'est plus un champ désactivé contenant « •••• » mais un texte « •••• » lu « montant masqué »,
  relié à l'étiquette du champ (`Money.field`, élément `<output>`).
- Recette : quatre fiches courtes dans `docs/recettes/` (index `README.md`), qui remplacent le parcours « Taux 11 » et les
  passages P1 / A1 de `docs/recette-manuelle.md` ; nouveau fichier d'essai `tests/fixtures/taux-cout-partiel.json`.

## Développement de la version 3 (avant le versionnement, jamais publié)

### 2026-10-30
- **Colonnes de la liste** (#13) : choisir les colonnes affichées, les ordonner (boutons Monter / Descendre), choix
  enregistré dans le projet ; Budget et Coût réel masqués tant qu'aucun montant n'existe. Largeurs de colonnes
  corrigées après un défaut signalé sous Firefox.
- **Budget, étape B : valeur acquise** (#12) : PV par palier, EV, AC, CV, SV, CPI, SPI avec voyants, trois hypothèses de
  prévision à terminaison (EAC) et VAC, diagramme CPI / SPI, points de situation, bloc dans le rapport. Baselines : dix au
  plus, trois affichées par vue, baseline initiale protégée, baseline de référence enregistrée dans le projet. Onglet
  Budget visible aussi avec des points de situation seuls.

### 2026-10-29
- **Budget, étape A** (#11) : budget et coût réel par tâche, provision, BAC, courbe en S des coûts, budget par catégorie,
  montants en entiers de centimes, masquage à l'écran, exports sans montants.

### 2026-10-16
- Arbitrages de la version 3 (#9) et décisions d'interface du budget (#10).

### 2026-10-15
- Application des arbitrages du 15 octobre 2026 (#7).

### 2026-10-09
- **GanttPro 3** (#6) : refonte complète à partir du cahier des charges.
- Intégration continue : mises à jour des actions GitHub par Dependabot (#2, #3, #4, #5 ; #8 le 16 octobre).

### 2026-10-08
- **Sécurité, vie privée et accessibilité** (#1) : correction des failles d'injection, politique de sécurité du contenu
  (CSP), polices intégrées.
