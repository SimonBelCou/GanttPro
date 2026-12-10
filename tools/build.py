#!/usr/bin/env python3
"""Assemble OpenPilojet v3 en un seul fichier HTML autonome (EX-18).

Sources :
    src/index.html      gabarit, avec les marqueurs <!--CSP-->, /*@STYLES@*/ et //@SCRIPT@
    src/styles/*.css    feuilles de style, concaténées dans l'ordre alphabétique
    src/js/core/*.js    moteur de calcul et données (sans DOM), dans l'ordre alphabétique
    src/js/ui/*.js      interface, dans l'ordre alphabétique

Tout le JavaScript est placé dans UNE fonction immédiatement exécutée, en mode strict :
aucun nom n'est exposé sur `window`.

Sécurité (CLAUDE.md, SECURITY.md) : la Content-Security-Policy autorise le script ET la
feuille de style par leur empreinte SHA-256. Ni 'unsafe-inline' ni 'unsafe-eval' : un
attribut style="" ou onclick="" injecté est bloqué par le navigateur. Les styles calculés
(positions des barres, couleurs) sont appliqués par le CSSOM (element.style.setProperty),
que la CSP n'interdit pas.

    python3 tools/build.py            # écrit OpenPilojet.html
    python3 tools/build.py --check    # échoue si OpenPilojet.html n'est pas à jour (CI)

Poids : le fichier assemblé ne dépasse pas 1 Mo (MAX_BYTES), sinon le build est refusé.

Version (SemVer, source unique : fichier VERSION à la racine) : injectée à la place du marqueur @VERSION@ du
gabarit (titre, <meta name="generator">) et de la chaîne '@VERSION@' du JavaScript (Model.APP_VERSION).
En mode --check, la concordance avec le CHANGELOG est aussi contrôlée (tools/version.py).
"""
import base64
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
OUT = ROOT / 'OpenPilojet.html'
VERSION_FILE = ROOT / 'VERSION'
SEMVER = re.compile(r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)')
JS_MARKER = "'@VERSION@'"
# Plafond de poids du fichier livré (Specs_fonctionnelles.md, annexe C.2, ligne 10 ; RGESN) : 1 Mo = 1 048 576 octets.
# Un dépassement refuse le build : alléger le code plutôt que relever le plafond sans arbitrage consigné.
MAX_BYTES = 1_048_576

# Motifs interdits dans les sources (règles A03 de CLAUDE.md) : contrôlés à chaque build.
FORBIDDEN_JS = [
    (r'\beval\s*\(', "eval() est interdit"),
    (r'\bnew\s+Function\s*\(', "new Function() est interdit"),
    (r'document\.write', "document.write est interdit"),
    (r'\son[a-z]+\s*=\s*["\'`]', "gestionnaire d'événement en ligne (onclick=…) interdit : utiliser data-click"),
    (r'\sstyle\s*=\s*["\'`]', "attribut style en ligne interdit (bloqué par la CSP) : utiliser le CSSOM"),
    (r'setAttribute\(\s*["\']style["\']', "setAttribute('style') interdit : utiliser element.style"),
    (r'setAttribute\(\s*["\']on[a-z]+["\']', "setAttribute('on…') interdit"),
    (r'console\.(log|info|debug|warn|error)\s*\(', "pas de journalisation : les noms de ressources sont des données personnelles"),
    (r'\b(fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon)\b', "aucun appel réseau (connect-src 'none')"),
    (r'localStorage|sessionStorage|indexedDB', "accès au stockage uniquement par le module storage (src/js/ui/10-storage.js)"),
]
STORAGE_MODULE = '10-storage.js'


def b64sha256(text: str) -> str:
    return base64.b64encode(hashlib.sha256(text.encode('utf-8')).digest()).decode()


def build_csp(script_hash: str, style_hash: str) -> str:
    return "; ".join([
        "default-src 'none'",
        f"script-src 'sha256-{script_hash}'",
        f"style-src 'sha256-{style_hash}'",   # pas de 'unsafe-inline' : styles calculés via le CSSOM
        "font-src data:",                     # polices intégrées
        "img-src data: blob:",                # export PNG, aperçus
        "connect-src 'none'",                 # aucune requête réseau
        "worker-src 'none'",
        "frame-src 'none'",
        "form-action 'none'",
        "base-uri 'none'",
        "object-src 'none'",
    ])


def lint(path: Path, code: str) -> list[str]:
    errors = []
    # Les commentaires et les chaînes de messages peuvent citer ces motifs : on retire les commentaires.
    stripped = re.sub(r'/\*.*?\*/', '', code, flags=re.S)
    stripped = re.sub(r'(^|[^:\\])//[^\n]*', r'\1', stripped)
    for pattern, why in FORBIDDEN_JS:
        if pattern.startswith('localStorage') and path.name == STORAGE_MODULE:
            continue
        for m in re.finditer(pattern, stripped):
            line = stripped[:m.start()].count('\n') + 1
            errors.append(f"{path.relative_to(ROOT).as_posix()}:{line}: {why}")
    return errors


TOP_DECL = re.compile(r'^(?:async\s+)?(?:function\*?|const|let|class)\s+([A-Za-z_$][\w$]*)', re.M)


def duplicate_declarations(files: list[Path]) -> list[str]:
    """Toutes les sources partagent une seule portée une fois assemblées : un même nom déclaré au premier niveau de deux
    fichiers (ou deux fois dans un fichier) empêcherait l'application de démarrer. On le refuse ici, avec les deux endroits."""
    seen, errors = {}, []
    for p in files:
        for m in TOP_DECL.finditer(p.read_text(encoding='utf-8')):
            where = f"{p.relative_to(ROOT).as_posix()}:{p.read_text(encoding='utf-8')[:m.start()].count(chr(10)) + 1}"
            if m.group(1) in seen:
                errors.append(f"{where}: « {m.group(1)} » est déjà déclaré dans {seen[m.group(1)]}")
            else:
                seen[m.group(1)] = where
    return errors


def js_files() -> list[Path]:
    return sorted((SRC / 'js' / 'core').glob('*.js')) + sorted((SRC / 'js' / 'ui').glob('*.js'))


def read_version() -> str:
    """Numéro lu dans VERSION : X.Y.Z strict (SemVer sans suffixe), sinon build refusé.
    Appelée par : assemble(), tools/version.py"""
    v = VERSION_FILE.read_text(encoding='utf-8').strip() if VERSION_FILE.exists() else ''
    if not SEMVER.fullmatch(v):
        raise SystemExit(f"Build refusé : le fichier VERSION doit contenir un numéro X.Y.Z (trouvé : « {v[:40]} »)")
    return v


def assemble() -> str:
    version = read_version()
    template = (SRC / 'index.html').read_text(encoding='utf-8')
    styles = '\n'.join(p.read_text(encoding='utf-8') for p in sorted((SRC / 'styles').glob('*.css')))
    errors, parts = [], []
    for p in js_files():
        code = p.read_text(encoding='utf-8')
        errors += lint(p, code)
        # as_posix : même en-tête « js/core/… » sous Windows que sous Linux, sinon le fichier et la CSP diffèrent.
        parts.append(f"// ── {p.relative_to(SRC).as_posix()} ──\n{code.rstrip()}\n")
    errors += duplicate_declarations(js_files())
    if errors:
        raise SystemExit("Build refusé :\n  " + "\n  ".join(errors))
    if re.search(r'\sstyle\s*=|\son[a-z]+\s*=', re.sub(r'<!--.*?-->', '', template, flags=re.S)):
        raise SystemExit("Build refusé : attribut style= ou on…= dans src/index.html")
    if '@VERSION@' not in template:
        raise SystemExit("Build refusé : le marqueur @VERSION@ manque dans src/index.html")
    template = template.replace('@VERSION@', version)
    js = "\n".join(parts)
    if js.count(JS_MARKER) != 1:
        raise SystemExit(f"Build refusé : la chaîne {JS_MARKER} doit apparaître une fois dans le JavaScript")
    js = js.replace(JS_MARKER, f"'{version}'")
    script = "\n(() => {\n'use strict';\n" + js + "})();\n"
    style = "\n" + styles + "\n"
    for marker in ('<!--CSP-->', '/*@STYLES@*/', '//@SCRIPT@'):
        if template.count(marker) != 1:
            raise SystemExit(f"Build refusé : le marqueur {marker} doit apparaître une fois dans src/index.html")
    html = template.replace('/*@STYLES@*/', style)
    html = html.replace('//@SCRIPT@', script)
    # Les empreintes portent sur le contenu exact des balises, après insertion. HTML ignore la casse des balises :
    # le comptage la fait ignorer aussi, sinon un <SCRIPT src=…> ou un second <Script> échapperait au contrôle
    # (alerte CodeQL py/bad-tag-filter du 9 décembre 2026 ; test dans tests/test_build.py).
    if len(re.findall(r'<script\b', html, re.I)) != 1 or len(re.findall(r'<style\b', html, re.I)) != 1:
        raise SystemExit("Build refusé : exactement un <script> et un <style> en ligne sont attendus.")
    scripts = re.findall(r'<script>(.*?)</script>', html, re.S | re.I)
    stylesheets = re.findall(r'<style>(.*?)</style>', html, re.S | re.I)
    if len(scripts) != 1 or len(stylesheets) != 1 or re.search(r'<script[^>]+src=', html, re.I):
        raise SystemExit("Build refusé : exactement un <script> et un <style> en ligne sont attendus.")
    if '</script' in script.lower() or '</style' in style.lower():
        raise SystemExit("Build refusé : une source contient une balise fermante.")
    csp = build_csp(b64sha256(scripts[0]), b64sha256(stylesheets[0]))
    html = html.replace('<!--CSP-->', f'<meta http-equiv="Content-Security-Policy" content="{csp}">')
    size = len(html.encode('utf-8'))
    if size > MAX_BYTES:
        raise SystemExit(f"Build refusé : OpenPilojet.html pèserait {size} octets, au-delà du plafond de 1 Mo ({MAX_BYTES} octets).")
    return html


def changelog_errors() -> list[str]:
    """Concordance VERSION / CHANGELOG.md, contrôlée par tools/version.py (chargé par son chemin : build.py peut être
    importé comme module par les tests, sans que tools/ soit dans le chemin de recherche).
    Appelée par : main()"""
    spec = importlib.util.spec_from_file_location('version', ROOT / 'tools' / 'version.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.check(read_version(), (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'))


def main() -> int:
    html = assemble()
    if '--check' in sys.argv[1:]:
        if not OUT.exists() or OUT.read_text(encoding='utf-8') != html:
            print("OpenPilojet.html n'est pas à jour : lancez « python3 tools/build.py » puis recommitez.")
            return 1
        errors = changelog_errors()
        if errors:
            print("Version incohérente :\n  " + "\n  ".join(errors))
            return 1
        print("OpenPilojet.html à jour, version concordante avec CHANGELOG.md.")
        return 0
    # newline='\n' : fins de ligne LF sur tout poste (Windows écrirait des CRLF), même fichier qu'en CI.
    OUT.write_text(html, encoding='utf-8', newline='\n')
    size = len(html.encode('utf-8'))
    print(f"OpenPilojet.html écrit ({size // 1024} Ko).")
    if size > MAX_BYTES * 9 // 10:
        # Avertissement seulement : voir venir le plafond avant que le build ne soit refusé.
        print(f"Attention : {size * 100 // MAX_BYTES} % du plafond de 1 Mo ; alléger avant d'ajouter du code.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
