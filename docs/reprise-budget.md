# Reprise — gestion du budget de GanttPro

Document de passage pour démarrer une conversation neuve. Lisez-le en entier avant de coder.
Aucune donnée réelle : tous les montants ci-dessous sont des exemples.

## 1. Où en est-on (8 décembre 2026)

- **Fait et fusionné dans `main`** : étapes A (PR #11) et B (PR #12, courbes PV / EV / AC et bloc du rapport PR #30),
  colonnes de la liste (PR #13), étape C taux de ressource (PR #14 et #26, recette Taux 1 à 15 faite le 7 décembre 2026),
  journal local d'erreurs (PR #31), versionnement et format de fichier 4 (PR #32), ergonomie de l'écran principal :
  légende fixée en bas, boutons en trois barres, hauteur réglable (PR #33 et #34), WebKit en CI (PR #23 et #24),
  CI en Node 26 (PR #35), ménage des documents (PR #36), ESLint, `package.json` et lockfile, plafond de 1 Mo (PR #37) ;
  `pip-audit`, CodeQL et Dependabot npm et pip (PR #38) ; en revue : veille du 9 décembre (PR #40), numéro 1.0.0 et
  décisions du 9 décembre. Version en préparation : 1.0.0 (non publiée).
- **Décision du 9 décembre 2026** : les suites de l'étape C sont reportées après la 1.0, dans des espaces Budget et Risques
  séparés du Gantt (Specs C.1). Ce document reste l'historique du chantier budget.
- **Reste à faire** avant la 1.0 : test de restauration du PCA, commentaires de rôle manquants, captures d'écran de
  `docs/img/`, puis publication de la 1.0.0 (`docs/recettes/publication-version.md`). Restent en l'état dans la 1.0 :
  Safari et appareils Apple (G15), audit RGAA (chantier D, `docs/plan-audit-rgaa.md`).
- Le détail daté ci-dessous est l'historique du chantier ; la source à jour reste `Specs_fonctionnelles.md`.

- Dépôt `SimonBelCou/GanttPro`. Fusionnés dans `main` : **étape A** du budget (PR #11), **étape B** valeur acquise (PR #12,
  après la recette Budget 15 à 20), **colonnes de la liste** (PR #13, recette Colonnes 1).
- Étape B faite : dix baselines au plus dont trois affichées par vue, baseline initiale protégée, baseline de référence
  enregistrée dans le projet ; PV par palier, EV, AC, CV, SV, CPI, SPI (« non calculable » avec raison), voyants et
  seuils par projet, ETC, EAC en trois hypothèses, VAC, diagramme CPI / SPI, points de situation (60 au plus,
  sans montants à l'export), bloc du rapport. Moteur : `src/js/core/43-evm.js` ; tests `tests/core/evm.test.mjs`,
  `tests/core/baselines.test.mjs`. Reste de l'étape B fait le 3 novembre 2026 (PR #30) : courbes PV / EV / AC dans le temps (`Evm.curves`, EF-151, RG-59, R-101, fiches `docs/recettes/courbes-pv-ev-ac.md` et `docs/recettes/rapport-valeur-acquise-points-seuls.md` ; PV continue sur la baseline de référence, EV et AC aux seuls points de situation et à aujourd'hui) et bloc « Valeur acquise » du rapport d'état avec des points seuls (décision X2).
- Colonnes de la liste (fusionné, PR #13) : choix et ordre des colonnes enregistrés dans le projet (`columns`) ; moteur `src/js/core/44-columns.js`, fenêtre `src/js/ui/74-columns.js`, tests `tests/core/colonnes.test.mjs`, recette « Colonnes 1 ».
- Étape A faite : budget et coût réel par tâche, devise, provision, BAC, baselines, courbe en S des coûts, onglet
  Budget du tableau de bord, bloc du rapport, export et impression « sans montants », masquage à l'écran, affichage
  compact (M, Md en français ; M, B en anglais), import de tableurs avec montants.
- Depuis la recette manuelle (29 octobre) : colonnes Budget et Coût réel distinctes dans la liste (EF-128), courbe
  des coûts corrigée quand la date du jour dépasse la grille, option « Inclure le coût réel des tâches en cours »
  (EF-129), bouton « Masquer les montants » dans les fenêtres Tableau de bord, Baselines et Rapport (EF-130) ; recette
  Budget 14 ; thème clair par défaut, raccourcis au survol, icône d'onglet intégrée. Cahier des charges : EX-29 à EX-38.
  Reste à valider par l'utilisateur : G15 (mobile).
- **Étape C (taux de ressource)**, fusionnée (PR #14 et #26, recette par fiches « Taux 1 à 15 » faite le 7 décembre 2026) : voir le § 3 bis. Moteur `src/js/core/46-rates.js`, interface `src/js/ui/71-rates.js`, tests
  `tests/core/taux.test.mjs` (R-92 à R-100) et la fin de `tests/test_v3_budget.py`.
- Reste à faire : ~~nouvelle tâche « versionnement »~~ (faite le 3 novembre 2026 : EX-42, RG-65, EF-153, EF-154) ; chantier D (dette, voir la demande du 30 octobre) ; et, en réserve, les
  suites de l'étape C listées au § 3 bis.
- Référence : `Specs_fonctionnelles.md` (source unique depuis le 2 novembre 2026 ; l'ancien cahier des charges en ligne
  est figé) : exigences EF-112 à EF-130 (5.21 ; EF-128 à EF-130 décrites par EX-36 à EX-38), règles
  RG-35 à RG-58 (6.8), recette R-71 à R-100 (9.7), décisions en annexe A.8, exigences EX-28 (recette manuelle),
  EX-39 (étape B), EX-40 (colonnes), EX-41 (étape C).
- Recette : `docs/recette-manuelle.md` (partie A, tout l'outil ; partie B, budget) et les faux projets de
  `tests/fixtures/`. Tests : `tests/test_v3_budget.py`, `tests/core/budget.test.mjs`.
- Le cadrage d'origine (Claude Doc « GanttPro — Cadrage de la gestion du budget »,
  https://claude.ai/code/artifact/5a393a3b-48d1-41d0-8751-f884c55e284a) est antérieur au développement : il parle
  d'un « format 4 » ; le budget est resté en format 3 avec des champs facultatifs (A.8), puis le versionnement a fixé le format 4 (PR #32, RG-65).

## 2. Règles à respecter (résumé, la référence reste `CLAUDE.md` et `SECURITY.md`)

- Ne jamais modifier `GanttPro.html` à la main : `python3 tools/build.py`.
- Après toute modification : `python3 tools/build.py`, `node --test tests/core/*.test.mjs`,
  `python3 tests/test_v3.py`, `python3 tests/test_v3_espace.py`, `PERF_FACTOR=2 python3 tests/test_v3_recette.py`,
  `PERF_FACTOR=2 python3 tests/test_v3_budget.py`, `PERF_FACTOR=2 python3 tests/test_v3_recette_manuelle.py` (les deux derniers
  sont lancés par la CI depuis le 31 octobre).
- Une exigence nouvelle = un test de plus. Toute fonction ou arbitrage est reporté dans `Specs_fonctionnelles.md`
  (exigence + annexe A ou journal C) et, si l'usage change, dans `docs/guide-utilisateur.md`.
- DOM par `h()` / `textContent`, jamais `innerHTML` ; actions par `data-click` et la table `ACTIONS` ;
  fenêtres par `Dialog` ; libellés par `I18n.t()` en français ET en anglais ; imports par `Model.sanitize`.
- Aucun appel réseau ; stockage seulement dans `src/js/ui/10-storage.js` ; aucun montant réel dans le dépôt.
- Commits avec les lignes `Co-Authored-By` et `Claude-Session` demandées par la session ; pas de sous-agent
  sans demande ; l'utilisateur veut des explications pas à pas.

## 3. Décisions de l'utilisateur (16 octobre 2026)

| Sujet | Décision |
|---|---|
| Taux de ressource | Cas général : taux moyen par rôle ou profil, fixé par la comptabilité. Externes : taux nominatif autorisé (donnée nécessaire). Concerne l'étape C. |
| Confidentialité | Export « sans montants » obligatoire ; rien ne sort sans export volontaire. |
| Compatibilité du format | Aucune contrainte tant que l'application est en développement. Tranché le 3 novembre 2026 : format 4 à la première publication, règle souple avec garde-fou (RG-65, EF-154). |
| Historique | Le budget est capturé avec la baseline (budgets des tâches, provision, BAC). |
| Montants | Entiers en centimes, plafonds à fixer. |
| Surpromesse | Rien à ajouter (mention dans le guide : l'outil ne remplace pas une comptabilité projet). |
| Colonne « Budget » dans la liste | Ajoutée dès l'étape A, **non masquable** au départ (accepté : elle alourdit la liste pour tous). Le **choix des colonnes et leur ordre** sera proposé ensuite, et rendra la colonne facultative. |
| Courbe en S des coûts | Dans l'**onglet « Budget »** du tableau de bord, pas superposée à la courbe d'avancement. Accompagnée d'un tableau de valeurs. |
| Masquer les montants à l'écran | **Oui** : interrupteur dans la barre d'outils. |

### 3 bis. Étape C, décisions de l'utilisateur (30 octobre 2026)

| Sujet | Décision |
|---|---|
| Unité du taux | **Par jour ouvré** (cohérent avec la durée en jours ouvrés et le « jour.homme » du cours). Pas de taux horaire. |
| Porteur du taux | **Table de profils de coût** (taux moyen fixé par la comptabilité) + **taux nominatif facultatif** par ressource, qui remplace celui du profil (prestataires externes). Les ressources renvoient au profil par son nom dans le fichier. |
| Historique | **Taux datés** : lignes « à partir du » (10 au plus par profil ou ressource, une seule par date, une ligne sans date = depuis le début). Coût calculé jour ouvré par jour ouvré. |
| Périmètre | **Taux de ressource seulement.** Types de dépenses (RH / CAPEX / OPEX), années, lignes hors tâche et consommation de la provision restent à faire. |
| Coût prévu et budget saisi | **Option 1 : le budget saisi reste la référence** du BAC, de l'EVM et des baselines. Le coût des ressources est calculé à côté (jours ouvrés × taux d'occupation × taux du jour), comparé au BAC avec l'écart ; il ne modifie jamais le budget. |
| Coût réel | **Estimation indicative hors AC** : coût prévu × avancement, jamais injectée dans le coût réel ni dans l'EVM (elle égalerait l'EV et ferait un CPI de 1). Le coût réel de la tâche reste les factures engagées saisies, comme dans le cours. |
| Ressource sans taux | **Non valorisée (0) et signalée** (« sans taux », « Total partiel : n affectations… »). |
| Affichage | Fiche de tâche, fiche de ressource, onglet Budget (tableau par ressource), exports JSON / Excel / CSV. Pas de colonne dans la liste, pas dans le rapport d'état ni l'impression pour l'instant. |
| Hypothèses prises sans question | Montants en centimes entiers, une devise par projet, un seul arrondi par affectation (moitié vers le haut, BigInt). Un taux est un montant : masquage à l'écran, case « Inclure les montants » ; export anonymisé sans taux nominatif ni colonnes de coût ; jamais vers MS Project. Dans un export sans noms de personnes, les profils sont renommés « Profil 1 », « Profil 2 »… (décision du 3 novembre 2026, Specs C.1). |

**Gardé en réserve (demande du 30 octobre) : passer plus tard à l'option 3**, un réglage de projet « Budget des tâches :
saisi / calculé depuis les ressources » (défaut « saisi », donc aucun projet existant ne bouge). Rien n'est à défaire pour y
arriver : les champs sont facultatifs et le coût calculé existe déjà (`Rates.compute`). Il faudrait alors trancher le sens du
champ « Budget » (total ou hors ressources), les imports / exports tableur, et doubler les tests EVM et baselines.

### Interface retenue (16 octobre 2026)

- Fiche de tâche : groupe « Budget » (budget, coût réel cumulé) ; récapitulative = somme des enfants en lecture seule.
- Réglages du projet : devise (une par projet) et provision globale.
- Modification en masse : budget ajouté aux champs modifiables.
- Tableau de bord : onglet « Budget » (BAC, coût réel, reste, tableau par catégorie, courbe en S des coûts), visible
  seulement si au moins un montant est saisi.
- Rapport d'état : bloc « Budget » activable ; baselines : colonne « BAC » dans la fenêtre des baselines.
- Export, impression, rapport, copie : case « Inclure les montants », **décochée par défaut**.
- Portée du masquage : tranchée (voir le tableau ci-dessus). Le stockage de son état passe par
  `src/js/ui/10-storage.js` et reste effaçable depuis les réglages.

**Valeurs par défaut confirmées par l'utilisateur le 16 octobre 2026** :

| Sujet | Décision |
|---|---|
| Ordre de livraison | Étape A puis étape B. |
| Coût réel | Cumulé par tâche, un champ ; il accepte l'engagé (paiements faits, en cours, factures engagées), à dire dans l'aide du champ. |
| Valeur acquise (EV) | Proportionnelle à l'avancement (exemple du cours : 40 % de 200 = 80). |
| Devise | Une par projet. |
| Récapitulative | Somme de ses enfants, en lecture seule. |
| Seuils CPI/SPI | Vert ≥ 1, orange de 0,9 à 1, rouge < 0,9, **réglables par projet**. Le texte (« en dépassement », « en retard ») accompagne toujours la couleur. Le 0,9 n'est pas dans les cours (ils disent seulement « sous 1 »). |
| Estimation à terminaison (EAC) | Les trois hypothèses du cours affichées ; **BAC/CPI en valeur principale** ; champ ETC facultatif qui active l'hypothèse AC + ETC. Aide : ces indicateurs sont moins pertinents en fin de projet. |
| Points de situation | Étape B, enregistrés sur geste explicite (jamais automatiquement). |
| Provision et BAC | BAC affiché **avec et sans provision** ; EV, PV, CPI et SPI calculés sur le **budget des tâches seul** (la provision n'est pas du travail réalisé). |
| Masquage à l'écran | Option 1 : **partout à l'écran** (liste, fiche, infobulles, onglet Budget, axes et valeurs de la courbe, tableau de valeurs, rapport). CPI et SPI ne sont pas des montants et restent visibles. Une valeur masquée est annoncée « montant masqué » aux lecteurs d'écran. Le masquage est **mémorisé** après rechargement. L'impression et l'export dépendent de la case « Inclure les montants ». |

## 4. Périmètre (détails dans le cadrage)

- **Étape A** : budget et coût réel par tâche, BAC (somme des tâches + provision globale), budgets dans les
  baselines, courbe en S des coûts (coût compté à la fin de la tâche), blocs dans le tableau de bord, le rapport
  d'état et les exports, export « sans montants ».
- **Étape B** : EV, PV, CV, SV, CPI, SPI, trois EAC (BAC/CPI ; AC+ETC ; AC+BAC−EV), VAC, courbes, diagramme
  CPI/SPI, points de situation.
- **Étape C** : taux de ressource (fait, § 3 bis) ; types de dépenses (RH, CAPEX, OPEX), années, lignes hors tâche,
  consommation de provision (restent à faire).

Scénario chiffré à reprendre comme test de recette (cours) : BAC 200, PV 100, AC 140, EV 80
→ CV −60, SV −20, CPI 0,57, SPI 0,8 ; EAC 351 / 240 / 260 ; VAC −151 / −40 / −60.

## 5. Points d'accroche dans le code

- `src/js/core/40-model.js` : `FORMAT = 3`, `LIMITS`, `sanitize` (liste blanche de champs ; baselines lues vers
  la ligne 346, champs `id, name, dur, deps, cat, start, end` par tâche de baseline), `serialize`, `newProject`.
  Les budgets y entrent comme entiers de centimes, avec plafond dans `LIMITS`.
- Poids 1 par tâche partout (décision du 15 octobre) : l'avancement global, les courbes en S et les récapitulatives
  se calculent par nombre de tâches ; le coût réel de la courbe en S compte les tâches terminées.
- Moteur sans DOM dans `src/js/core/` ; interface dans `src/js/ui/` (fichiers triés par nom, concaténés).
- Textes : `src/js/core/50-i18n.js` (test de complétude FR/EN).

## 6. Ordre de travail suivi au départ (historique, 16 octobre 2026)

1. Lire ce fichier, `CLAUDE.md`, le cadrage (section 8 incluse) et l'annexe A de `Specs_fonctionnelles.md`.
2. (Fait le 16 octobre 2026 : toutes les valeurs du paragraphe 3 sont confirmées.)
3. Écrire dans `Specs_fonctionnelles.md` : exigences EF (étape A), règles de gestion, scénarios chiffrés de recette,
   annexe A (arbitrages ci-dessus).
4. Développer l'étape A : modèle et moteur d'abord (tests `tests/core/`), puis interface, traductions, exports,
   guide utilisateur, tests d'interface et axe-core.
5. Ouvrir la tâche « versionnement de GanttPro » et l'étape B ensuite.

## 7. Autres restes à faire (hors budget)

- Guide de recette manuelle `docs/recette-manuelle.md` + faux projets JSON dans `tests/fixtures/` (règle 5 de `CLAUDE.md`) :
  fait (parties A et B, jusqu'aux fiches Taux, dans `docs/recettes/`) ; il absorbe la fiche EX-16 (Firefox, Safari, tablette).
- [x] Plan d'audit RGAA EX-05 dans `docs/` : rédigé le 3 novembre 2026 (`docs/plan-audit-rgaa.md`). Reste à réaliser l'audit.
- [x] Hauteur réglable de la zone (PR #33) ; le choix et l'ordre des colonnes sont faits (PR #13). Reste facultatif : mémoriser la mise en page.
- ~~Mesurer EX-15 (1000 tâches) sans `PERF_FACTOR`.~~ Fait le 3 novembre 2026 : 223 ms en médiane pour 500 ms de seuil (`PCA.md` §5, « Mesures de performance »). Regroupement d'EX-25 sous 100 ms : fait (PR #28).
- [x] **Légende fixée en bas de la fenêtre** (fait, PR #33 ; demande du propriétaire du produit, 3 novembre 2026) : la zone du Gantt prend
  toute la hauteur disponible et la légende (types de tâches, ressources, statuts) reste visible en bas, sans défiler
  avec le diagramme. À vérifier : petits écrans, zoom 200 %, impression, mode « Plein écran du Gantt ».
- [x] **Rendre la légende repérable** (remarque du propriétaire du produit en recette, 7 décembre 2026) — **fait et validé en recette le 8 décembre 2026** (titre seul en vue normale, A.9 ligne 7, PR #33) : même fixée en bas,
  on voit mal qu'une légende existe, car son titre « Légende » n'apparaît qu'en plein écran du Gantt (EF-155). À traiter
  sur la branche ergonomie avant sa PR : titre visible en vue normale aussi, à arbitrer (titre seul ou titre repliable),
  avec un test et une étape dans la fiche `ecran-hauteur-legende.md`. Ordre des branches inchangé (décision du même jour).
- [x] **Revoir la position et l'ordre des boutons** (fait : trois barres par thème, PR #33 ; même demande) : certains sont bien placés, d'autres non. L'interface
  doit être claire et logique, chaque élément à l'endroit où on le cherche. Constats de départ, à confirmer avec le
  propriétaire du produit avant toute maquette :
  - la barre du haut mêle sur deux lignes la création (tâche, jalon, récapitulative), les fenêtres de gestion
    (Ressources, Catégories, Étiquettes, Calendrier, Baselines…), l'affichage (Liens, zoom, charge, thème, langue),
    l'historique (Annuler, Rétablir) et les fichiers (Nouveau, Importer, Exporter, Bibliothèque) ;
  - « Annuler » et « Rétablir » sont au milieu, entre « Masquer les montants » et le zoom ;
  - la barre de la liste (Rechercher, Filtres, Grouper, Trier, Figer, Colonnes, Plein écran…) passe sur deux lignes ;
  - la barre de sélection (Modifier en masse, Dupliquer, Supprimer…) apparaît entre la barre de la liste et la liste.
  Livrables attendus : proposition de regroupement (maquette), exigences et arbitrage dans `Specs_fonctionnelles.md`,
  parcours de recette (CLAUDE.md §13.6) ; ordre de tabulation et accessibilité inchangés ou améliorés (§13.8).
- [x] **Recette par petits paquets** (demande du 4 novembre 2026, règle `CLAUDE.md` §13.6 point 7) : fiches courtes dans
  `docs/recettes/` avec leur index ; recette de l'étape C (Taux 1 à 15, Fenêtres 1) faite le 7 décembre 2026.
