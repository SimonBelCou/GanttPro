# Journal des changements

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/). Chaque entrée renvoie à la pull request qui l'a
livrée. L'application affiche la version `3.0.0` (constante `APP_VERSION` de `src/js/ui/87-settings.js`) ; le dépôt
n'a pas encore d'étiquette Git de version : le versionnement de l'application et du format de fichier est un chantier
prévu (Specs_fonctionnelles.md, annexe A.8, ligne 8).

À chaque modification : ajouter une ligne sous « Non publié » dans la même pull request (CLAUDE.md §13.6).

## Non publié

### Tests
- **Fuseaux horaires et changements d'heure** : `tests/core/fuseaux.test.mjs` (6 tests) et une étape de CI qui lance toute la suite
  du moteur sous 5 fuseaux (UTC, Europe/Paris, America/New_York, Pacific/Kiritimati, Pacific/Pago_Pago). Aucun défaut du
  moteur trouvé ; aucun changement de code livré.

### Documentation et organisation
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

### Outillage et CI
- **Firefox en CI** : nouveau job `firefox` (bloquant) qui lance `tests/test_v3.py` et `tests/test_v3_espace.py`
  sous Firefox, contrôles axe compris, sans mesures de temps (décisions O4 et O5, Specs annexe C). Variable `BROWSER`
  dans les tests ; sous Firefox, le copier-coller passe par de vrais Ctrl + C / Ctrl + V (Firefox ignore le
  `clipboardData` d'un `ClipboardEvent` simulé) et les messages « Content-Security-Policy » sont reconnus comme
  violations CSP. Aucun défaut de GanttPro constaté sous Firefox.
- **Actions GitHub épinglées** sur le SHA complet du commit de leur étiquette, version en commentaire (`checkout` v7.0.1,
  `setup-python` v7.1.0, `setup-node` v7.1.0, `gitleaks-action` v3.0.0) : une étiquette déplacée ne peut plus changer le
  code exécuté par la CI. Aucun changement de version ; Dependabot continue de proposer les mises à jour.
- **Playwright épinglé** en 1.64.1 dans la CI et dans les commandes de `CLAUDE.md`, `README.md` et `PCA.md`.
- **Fins de ligne LF** imposées par un nouveau `.gitattributes` : sous Windows avec `core.autocrlf=true`,
  `node tools/dependances.mjs --check` et deux tests de `tests/core/fichiers.test.mjs` échouaient (fichiers extraits en
  CRLF). Le dépôt était déjà entièrement en LF : la renormalisation ne change aucun fichier, `GanttPro.html` est identique.

## 3.0.0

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
