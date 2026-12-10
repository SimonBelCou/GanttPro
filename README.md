# 🔧 OpenPilojet

OpenPilojet est un éditeur de diagramme de Gantt complet et autonome, livré en **un seul fichier HTML** : ouvrez
`OpenPilojet.html` dans votre navigateur et planifiez, sans installation, sans compte, sans serveur et sans connexion.

OpenPilojet s'appelait GanttPro jusqu'à la version 1.0.0.

**Mode d'emploi complet : [docs/guide-utilisateur.md](docs/guide-utilisateur.md).** Faire créer ou modifier un projet par une IA : [docs/guide-ia-json.md](docs/guide-ia-json.md).

**Pour reprendre le projet :** [Specs_fonctionnelles.md](Specs_fonctionnelles.md) (spécifications, source unique) · [Architecture.md](Architecture.md) (structure et schémas) · [PCA.md](PCA.md) (continuité, reprise, codes d'erreur) · [CHANGELOG.md](CHANGELOG.md) (historique) · [docs/veille-securite.md](docs/veille-securite.md) (veille) · [docs/plan-audit-rgaa.md](docs/plan-audit-rgaa.md) (plan d'audit d'accessibilité).

![Écran principal d'OpenPilojet avec un projet d'exemple](docs/img/02-principal.png)

## ✨ Fonctionnalités (version 1.0)

### 📋 Planification
- Tâches, jalons et tâches récapitulatives sur 5 niveaux ; durées en jours ouvrés
- Liens fin-début, début-début, fin-fin et début-fin, avec délai positif ou négatif ; boucles refusées
- Date imposée, « ne pas commencer avant », échéance
- Calendrier du projet : semaine de travail, jours fériés (France, Alsace-Moselle, Belgique, Allemagne, Royaume-Uni, États-Unis, Suisse), jours chômés
  et jours travaillés exceptionnels
- Chemin critique calculé sur le planning réel (liens, ressources, échéances)

### 👥 Ressources et charge
- Ressources avec capacité, absences et affectations multiples à un taux
- Trois modes : lissage dans la marge (la fin ne bouge pas), nivellement automatique, sans nivellement
- Conflits de surcharge et d'absence signalés en texte ; fenêtre « Résoudre… » avec propositions simulées
  (déplacer, réaffecter, arbitrer l'ordre) : rien n'est appliqué sans votre accord
- Histogramme de charge par ressource, avec absences hachurées

### ✏️ Édition
- Gestes sur la grille : déplacer, allonger, lier, régler l'avancement ; équivalents clavier
- Mise en page : séparateur liste/Gantt réglable, colonnes à choisir, ordonner (enregistrées dans le projet), redimensionner et figer, plein écran du Gantt
- Sélection multiple, modification en masse, copier-coller (y compris depuis un tableur)
- Recherche sans accents, filtres combinables, regroupement par ressource, catégorie ou statut
- Annuler / rétablir sur 50 pas ; notes, commentaires datés, étiquettes

### 📈 Suivi et compte rendu
- Avancement, dates réelles, statuts, écarts en jours ouvrés
- Baselines (10, dont 3 affichées par vue ; la première est la baseline initiale) et versions (10) ; tableau de bord avec courbe en S et tableau de suivi
- Rapport d'état avec voyant, à imprimer, enregistrer en PDF ou copier en texte ; impression du Gantt

### 💶 Budget et valeur acquise
- Budget et coût réel par tâche, provision, BAC, courbe en S des coûts, budget par catégorie ; montants facultatifs, masquables à l'écran, exclus à la demande des exports et du rapport
- Profils de coût et taux des ressources (par jour ouvré, avec lignes datées et taux nominatif des prestataires) : coût des ressources par tâche, par ressource et face au budget saisi, signalement des ressources sans taux ; le budget saisi reste la référence
- Valeur acquise à la date du jour sur la baseline de référence : PV, EV, AC, CV, SV, CPI, SPI avec voyants, prévisions à terminaison (EAC, VAC), diagramme CPI / SPI, points de situation

### 💾 Fichiers et projets
- Export JSON (protection par mot de passe en option), Excel, CSV, MS Project XML, image PNG ; export sans noms de personnes
- Import de projets OpenPilojet (y compris 2.3), MS Project, Excel et CSV avec un assistant
- Dix projets en onglets, bibliothèque locale, modèles, sauvegarde automatique facultative

### 🌍 Interface
- Français et anglais ; thèmes clair (par défaut), sombre ou système ; raccourcis clavier au survol des boutons ; utilisable au clavier, au doigt et sur petit écran

## 📦 Versions et téléchargement

Chaque version publiée (numérotation SemVer : le premier chiffre change quand le format de fichier change) est une
[release GitHub](https://github.com/SimonBelCou/OpenPilojet/releases) avec deux fichiers : `OpenPilojet.html` et son empreinte
`OpenPilojet.html.sha256`. Le numéro de version figure dans le titre de l'onglet et dans l'aide (« ? »).

Vérifier qu'un fichier téléchargé n'a pas été altéré (les deux fichiers dans le même dossier) :

```bash
sha256sum -c OpenPilojet.html.sha256
```

Sous Windows (PowerShell), comparer `Get-FileHash OpenPilojet.html -Algorithm SHA256` à la valeur du fichier `.sha256`.
Un projet enregistré par une version plus récente peut ne pas s'ouvrir dans une version plus ancienne : un format de
fichier plus récent est refusé avec la version requise.

## 🖥 Compatibilité

| Navigateur | Support |
|---|---|
| Chrome / Chromium / Edge | ✅ Testé automatiquement à chaque modification |
| Firefox | ✅ Testé automatiquement à chaque modification (parcours, sécurité, accessibilité ; les temps de réponse ne sont mesurés que sous Chromium) |
| Safari | ✅ Visé. WebKit (moteur de Safari, via Playwright) est testé automatiquement comme Firefox, mais ce n'est pas Safari : la recette manuelle sur un vrai Safari / iPad reste nécessaire |
| Smartphone | Non visé, consultation seulement (liste repliée, écran en paysage ; décision du 8 décembre 2026) |

## 🔒 Sécurité

Le principal risque est un fichier de projet malveillant. OpenPilojet contrôle chaque fichier champ par champ avant de l'ouvrir,
n'insère jamais de texte comme du code et applique une `Content-Security-Policy` stricte, sans `'unsafe-inline'`, qui
interdit tout script non prévu et toute requête réseau. Détails et signalement d'une faille : [SECURITY.md](SECURITY.md).

## 🕵️ Vie privée (RGPD)

- **Fonctionnement 100 % local** : aucune donnée n'est transmise (aucun appel réseau, aucune police externe, aucun cookie,
  aucun traceur, aucune statistique).
- **Données traitées** : noms de tâches, noms et rôles des ressources (qui peuvent être des **données personnelles**), dates et
  avancements. Elles restent dans l'onglet tant que vous ne les exportez pas.
- **Stockage sur l'appareil** : seulement les réglages, et la bibliothèque ou la sauvegarde automatique si vous les utilisez
  (désactivée par défaut, protégeable par mot de passe). Tout s'efface depuis Réglages > « Effacer toutes les données ».
- **Minimisation** : préférez des prénoms, des initiales ou des fonctions ; l'export sans noms de personnes remplace les noms.

## ♿ Accessibilité

Objectif : WCAG 2.1 niveau AA et RGAA 4.1. État actuel : **partiellement conforme**.
- Tout se fait au clavier, focus visible, fenêtres accessibles, informations jamais données par la seule couleur,
  équivalents texte des graphiques, deux thèmes contrastés, mouvement réduit respecté, 360 px de large et zoom 200 %.
- Contrôle automatique axe-core : aucune violation sur l'écran principal et chaque fenêtre.
- Pas encore d'audit RGAA complet ni d'essai avec des utilisateurs de technologies d'assistance. L'image PNG n'est pas accessible.

Un défaut d'accessibilité ? Ouvrez une issue.

## 📁 Structure du projet

```text
OpenPilojet.html             ← Application livrée (assemblée par tools/build.py, ne pas modifier à la main)
src/                      ← Sources : js/core (moteur), js/ui (interface), styles, index.html
tools/build.py            ← Assemble OpenPilojet.html, calcule la CSP, refuse les constructions dangereuses
tools/version.py          ← Concordance VERSION / CHANGELOG, notes de publication, contrôle d'étiquette
tools/dependances.mjs     ← Dépendances entre fonctions : commentaires « Appelle / Appelée par » et graphe (contrôlé en CI)
tools/captures.py         ← Refait les captures d'écran de docs/img/ sur un projet fictif
tools/recette_webkit.py   ← Ouvre OpenPilojet dans une fenêtre WebKit pour faire la recette « Safari » sans Mac ni iPad
tests/                    ← core/ (node --test, scénarios de recette) et tests de bout en bout (Chromium, Firefox, WebKit)
docs/                     ← Guide utilisateur, guide « IA » (prompts pour créer ou modifier un projet JSON), recette manuelle, plan d'audit RGAA, veille sécurité, captures d'écran
.github/workflows/ci.yml  ← CI : build à jour, syntaxe, tests, accessibilité, gitleaks
CLAUDE.md                 ← Règles de développement (texte générique, puis spécificités d'OpenPilojet au §13)
.claude/                  ← Règles et agents « numérique responsable » de l'INR (eco-check, accessibilite-check), importés par CLAUDE.md §13.10
Specs_fonctionnelles.md   ← Spécifications : exigences, règles de gestion, recette R-xx, arbitrages (source unique)
Architecture.md           ← Contexte, briques, flux, modules (schémas Mermaid)
PCA.md                    ← Plan de continuité : hébergement, reprise, problèmes récurrents, codes d'erreur
CHANGELOG.md              ← Journal des changements
SECURITY.md               ← Politique de sécurité et signalement
THIRD_PARTY_LICENSES.md   ← Licences des polices intégrées (SIL OFL 1.1)
```

## 🧪 Développement

```bash
python3 tools/build.py                       # assemble OpenPilojet.html depuis src/
python3 tests/test_build.py                  # fichier assemblé identique sous Windows et Linux
node --test tests/core/*.test.mjs            # moteur et scénarios chiffrés (sans dépendance)
pip install -r requirements-dev.txt && python3 -m playwright install chromium firefox webkit
npm ci                                       # outils Node épinglés par package-lock.json
npm run lint                                 # ESLint : outils, tests et script assemblé
python3 tests/test_v3.py
python3 tests/test_v3_espace.py
python3 tests/test_v3_journal.py
python3 tests/test_v3_clic_change.py
BROWSER=firefox python3 tests/test_v3.py      # mêmes parcours sous Firefox
BROWSER=firefox python3 tests/test_v3_espace.py
BROWSER=firefox python3 tests/test_v3_journal.py
BROWSER=firefox python3 tests/test_v3_budget.py
BROWSER=firefox python3 tests/test_v3_clic_change.py
BROWSER=webkit python3 tests/test_v3.py       # mêmes parcours sous WebKit
BROWSER=webkit python3 tests/test_v3_espace.py
BROWSER=webkit python3 tests/test_v3_journal.py
BROWSER=webkit python3 tests/test_v3_budget.py
BROWSER=webkit python3 tests/test_v3_clic_change.py
python3 tests/test_v3_recette.py             # PERF_FACTOR=2 sur une machine lente
python3 tests/test_v3_budget.py              # budget, valeur acquise, colonnes, taux des ressources
python3 tests/test_v3_recette_manuelle.py    # projets d'essai de la recette manuelle (tests/fixtures/)
node tools/dependances.mjs                   # commentaires « Appelle / Appelée par » et graphe d'Architecture.md
node --test tests/test_dependances.mjs
```

Règles de code (détail dans [CLAUDE.md](CLAUDE.md)) : DOM construit avec `h()` (jamais `innerHTML`), aucun gestionnaire
inline (`data-click` + table `ACTIONS`), `safeColor()` pour les couleurs, `Model.sanitize` pour toute donnée importée.

Référence fonctionnelle : [Specs_fonctionnelles.md](Specs_fonctionnelles.md) (exigences, règles de calcul, scénarios de recette, arbitrages). Toute modification de fonction est reportée dans ce fichier, dans la même pull request que le code.

## 📄 Licence

Ce projet est distribué sous licence MIT (voir [LICENSE](LICENSE)). Vous êtes libre de l'utiliser, le modifier et le redistribuer.

## 🤝 Contribution

Les contributions sont les bienvenues : ouvrez une issue ou une pull request. Une pull request doit garder la CI au vert
(fichier assemblé à jour, tests, accessibilité, gitleaks) et mettre à jour les documents concernés (CLAUDE.md §7 et §8).
