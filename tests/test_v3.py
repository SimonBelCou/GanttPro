#!/usr/bin/env python3
"""Tests de bout en bout d’OpenPilojet v3 (OpenPilojet.html) : Chromium, Firefox ou WebKit headless, CSP réellement appliquée.

    python3 tools/build.py
    pip install -r requirements-dev.txt && python3 -m playwright install chromium firefox webkit
    npm ci                                  # audit d'accessibilité (WCAG 2.1 AA)
    python3 tests/test_v3.py                   # Chromium (défaut)
    BROWSER=firefox python3 tests/test_v3.py   # Firefox (décision O4 du 3 novembre 2026)
    BROWSER=webkit python3 tests/test_v3.py    # WebKit de Playwright (décision O6 du 4 novembre 2026)

Couvre : CSP (script et style par empreinte, aucun réseau), import malveillant (XSS, refus complet),
parcours clavier et souris (ajout, édition, dépendances, boucle refusée, annuler/rétablir),
ressources et conflits, export/réimport, langue, fermeture avec modifications, accessibilité.
"""
import json
import os
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
HTML = Path(os.environ.get('GANTT_HTML', ROOT / 'OpenPilojet.html'))
AXE = Path(os.environ.get('AXE_JS', ROOT / 'node_modules' / 'axe-core' / 'axe.min.js'))
# Navigateur des tests : « chromium » (défaut), « firefox » ou « webkit ». Les mesures de temps (EX-15, EX-25) restent
# propres à Chromium (tests/test_v3_recette.py, qui n'est pas lancé sous Firefox ni WebKit : décisions O4 et O6, Specs annexe C).
BROWSER = os.environ.get('BROWSER', 'chromium')
if BROWSER not in ('chromium', 'firefox', 'webkit'):
    sys.exit(f"BROWSER={BROWSER!r} : valeurs possibles « chromium », « firefox » ou « webkit ».")

results = []


def launch(p):
    """Lance le navigateur choisi par BROWSER et renvoie l'objet Browser de Playwright.

    --no-sandbox n'existe que pour Chromium (bac à sable indisponible dans le conteneur de la CI).
    Sous Firefox, les deux préférences de test autorisent navigator.clipboard.readText() sans le menu
    « Coller » que Firefox affiche à l'utilisateur : c'est l'équivalent des permissions presse-papiers
    accordées à Chromium par new_context(), qui ne les connaît pas pour Firefox.
    WebKit n'a besoin d'aucune option de lancement : ses permissions presse-papiers passent par new_context().
    """
    if BROWSER == 'firefox':
        return p.firefox.launch(firefox_user_prefs={'dom.events.asyncClipboard.readText': True,
                                                    'dom.events.testing.asyncClipboard': True})
    if BROWSER == 'webkit':
        return p.webkit.launch()
    return p.chromium.launch(args=['--no-sandbox'])


def is_webkit_select_css(text):
    """Vrai pour les deux messages de console propres à WebKit, sans lien avec un défaut d’OpenPilojet :
    la feuille de style interne des <select> (voir is_csp_message) et le chargement refusé de l'image « x »
    des charges XSS d'essai (<img src=x>), que WebKit signale en erreur au lieu de la violation CSP."""
    return BROWSER == 'webkit' and (text.startswith('Refused to apply a stylesheet because')
                                    or (text.startswith('Not allowed to load local resource: ') and text.endswith('/x')))


def is_csp_message(text):
    """Vrai si un message de console signale une violation de la CSP.

    Chromium écrit « Content Security Policy » ou « Refused to … », WebKit « Refused to … », Firefox « Content-Security-Policy: … ».
    """
    if is_webkit_select_css(text):
        # Particularité de WebKit, reproduite sur une page de deux lignes sans OpenPilojet : sous un style-src strict,
        # chaque <select> déclenche ce message pour la feuille de style interne du navigateur. Les violations
        # d'un style ou d'un script de la page (« Refused to apply inline style », « Refused to execute … ») restent comptées.
        return False
    return 'Content Security Policy' in text or 'Content-Security-Policy' in text or 'Refused' in text


def read_clipboard(pg):
    """Texte du presse-papiers. Chromium et Firefox : navigator.clipboard.readText().

    WebKit de Playwright refuse readText() (menu « Coller » réservé à l'utilisateur) et ne colle pas par Ctrl + V :
    new_context() y installe donc un espion de navigator.clipboard.writeText() qui garde le dernier texte écrit
    par l'application. Ce qui est vérifié reste le texte qu’OpenPilojet envoie au presse-papiers.
    """
    if BROWSER != 'webkit':
        return pg.evaluate("navigator.clipboard.readText()")
    return pg.evaluate("window.__lastClipboardText || ''")


def new_context(browser, **options):
    """Ouvre un contexte de navigation ; accorde la lecture et l'écriture du presse-papiers sous Chromium.

    Firefox refuse ces noms de permission (« Unknown permission ») : il passe par les préférences de launch().
    """
    ctx = browser.new_context(**options)
    if BROWSER == 'chromium':
        ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    elif BROWSER == 'webkit':
        ctx.add_init_script("""(() => { const c = navigator.clipboard; if (!c) return; const w = c.writeText.bind(c);
            c.writeText = (t) => { window.__lastClipboardText = t; return w(t); }; })();""")
    return ctx


def check(name, ok, extra=''):
    results.append((name, bool(ok)))
    print(('OK    ' if ok else 'ECHEC '), name, '' if ok else extra)


def xss(n):
    return f"<img src=x onerror=(window.__xss=window.__xss||[]).push({n})>"


VERSION = (Path(__file__).resolve().parent.parent / 'VERSION').read_text(encoding='utf-8').strip()


def project(**over):
    p = {
        'format': 3, 'name': 'Projet de test', 'projectStart': '2026-01-05',
        'tasks': [
            {'id': 'A', 'name': 'Conception', 'dur': 5, 'res': 'Alice', 'cat': 'Etudes'},
            {'id': 'B', 'name': 'Réalisation', 'dur': 3, 'deps': ['A'], 'res': 'Alice', 'cat': 'Etudes'},
        ],
        'resources': [{'name': 'Alice'}], 'categories': [{'name': 'Etudes', 'color': '#4d9fff'}],
    }
    p.update(over)
    return p


def open_disc(pg, btn):
    """Déplie la liste « Fichier ▾ » ou « Colonnes ▾ » si elle est repliée (EF-156)."""
    if pg.get_attribute(btn, 'aria-expanded') != 'true':
        pg.click(btn)


def axe_check(pg, label):
    if not AXE.exists():
        check(f'axe : {label} (axe-core absent, ignoré)', True)
        return
    if not pg.evaluate('!!window.axe'):
        pg.evaluate(AXE.read_text(encoding='utf-8'))
    res = pg.evaluate("""() => axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']}})
                          .then(r => r.violations.map(v => v.id + ' (' + v.nodes.length + ') ' + v.nodes.slice(0, 2).map(n => n.target.join(' ')).join(' | ')))""")
    check(f'axe : {label} sans violation', not res, res)


def main():
    tmp = Path(tempfile.mkdtemp())
    files = {}
    def write(name, obj):
        f = tmp / name
        f.write_text(obj if isinstance(obj, str) else json.dumps(obj), encoding='utf-8')
        files[name] = str(f)
    write('ok.json', project())
    write('evil.json', project(name=xss(1), desc=xss(2), tasks=[
        {'id': 'A', 'name': xss(3), 'dur': 5, 'res': xss(4), 'cat': xss(5), 'notes': xss(6)}],
        resources=[{'name': xss(4), 'role': xss(7)}], categories=[{'name': xss(5), 'color': '#123456'}]))
    write('badid.json', project(tasks=[{'id': "');alert(1);//", 'name': 'x', 'dur': 1}]))
    write('badcolor.json', project(resources=[{'name': 'Alice', 'color': 'red" onmouseover="window.__xss=9'}]))
    write('cycle.json', project(tasks=[{'id': 'A', 'name': 'a', 'dur': 1, 'deps': ['B']}, {'id': 'B', 'name': 'b', 'dur': 1, 'deps': ['A']}]))
    # Boucle de 120 tâches : le message de refus est assez long pour déborder d'une fenêtre à 400 % de zoom (EF-160).
    write('cycle-long.json', project(tasks=[{'id': f'T{i:03d}', 'name': f't{i}', 'dur': 1, 'deps': [f'T{(i + 1) % 120:03d}']} for i in range(120)]))
    write('huge.json', '{"tasks":[],"pad":"' + 'x' * (5 * 1024 * 1024 + 10) + '"}')
    write('conflict.json', project(tasks=[
        {'id': 'A', 'name': 'Conception', 'dur': 5, 'res': 'Alice'},
        {'id': 'B', 'name': 'Revue', 'dur': 3, 'res': 'Alice', 'forcedStart': '2026-01-07'}]))
    write('edit.json', project(leveling='off', tasks=[
        {'id': 'A', 'name': 'Alpha', 'dur': 5}, {'id': 'B', 'name': 'Bravo', 'dur': 3, 'deps': ['A']},
        {'id': 'C', 'name': 'Charlie', 'dur': 2}, {'id': 'D', 'name': 'Delta', 'dur': 4, 'tags': ['urgent']}], resources=[{'name': 'Alice'}, {'name': 'Bob'}]))
    write('sheet.csv', 'N°;Nom;Durée;Prédécesseurs;Ressources\n1;Cadrage;3;;Alice\n2;Maquette;4;1;Bob\n3;=HYPERLINK("x");2;9;\n4;Recette;abc;2;\n')
    write('level.json', project(leveling='level', tasks=[
        {'id': 'A', 'name': 'Conception', 'dur': 3, 'res': 'Alice'}, {'id': 'B', 'name': 'Revue', 'dur': 2, 'res': 'Alice'}]))

    # Build : un nom déclaré deux fois au premier niveau (toutes les sources partagent une portée) est refusé avec les
    # deux endroits, au lieu d'une application qui ne démarre plus (défaut rencontré le 31/10/2026).
    import importlib.util
    spec = importlib.util.spec_from_file_location('gp_build', ROOT / 'tools' / 'build.py')
    build = importlib.util.module_from_spec(spec); spec.loader.exec_module(build)
    (tmp / 'a.js').write_text('function aide() {}\nconst Truc = (() => {\n  const local = 1;\n})();\n', encoding='utf-8')
    (tmp / 'b.js').write_text('const aide = 2;\n  const local = 3;\n', encoding='utf-8')
    build.ROOT = tmp
    dups = build.duplicate_declarations([tmp / 'a.js', tmp / 'b.js'])
    check('build : déclaration en double refusée, avec ses deux emplacements (les noms internes aux modules sont libres)',
          len(dups) == 1 and 'b.js:1' in dups[0] and 'aide' in dups[0] and 'a.js:1' in dups[0], dups)
    build.ROOT = ROOT
    check('build : aucune déclaration en double dans les sources', build.duplicate_declarations(build.js_files()) == [])

    with sync_playwright() as p:
        browser = launch(p)
        print(f'Navigateur : {BROWSER} {browser.version}')
        ctx = new_context(browser, viewport={'width': 1500, 'height': 950}, locale='fr-FR', accept_downloads=True)
        pg = ctx.new_page()
        errors, csp = [], []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('console', lambda m: csp.append(m.text) if is_csp_message(m.text)
              else (errors.append(m.text) if m.type == 'error' and not is_webkit_select_css(m.text) else None))
        pg.clock.set_fixed_time('2026-01-14T10:00:00')
        pg.goto(HTML.as_uri())
        pg.wait_for_selector('#task-rows tr')

        # ── Chargement et CSP ──────────────────────────────────────────────────────────────
        check('aucune erreur ni violation CSP au chargement', not errors and not csp, (errors, csp))
        check('icône de l\'onglet intégrée (data:), aucune requête /favicon.ico', (pg.get_attribute('link[rel=icon]', 'href') or '').startswith('data:'))
        meta = pg.get_attribute('meta[http-equiv="Content-Security-Policy"]', 'content')
        check("CSP sans 'unsafe-inline' ni 'unsafe-eval'", 'unsafe' not in meta, meta)
        check('polices intégrées chargées', pg.evaluate("document.fonts.load('600 14px Sora').then(() => document.fonts.check('600 14px Sora'))"))
        pg.evaluate("""() => {
            document.body.insertAdjacentHTML('beforeend', '<img id="probe" src="x" onerror="window.__csp1=1"><div id="probe2" style="width:123px"></div>');
            const s = document.createElement('script'); s.textContent = 'window.__csp2 = 1'; document.body.appendChild(s);
        }""")
        pg.wait_for_timeout(200)
        check('CSP : gestionnaire inline injecté bloqué', not pg.evaluate('!!window.__csp1'))
        check('CSP : script injecté bloqué', not pg.evaluate('!!window.__csp2'))
        check('CSP : attribut style injecté bloqué', pg.evaluate("document.getElementById('probe2').getBoundingClientRect().width") != 123)
        check('CSP : aucune requête réseau', pg.evaluate("fetch('https://example.com').then(() => 'sortie').catch(() => 'bloquée')") == 'bloquée')
        pg.evaluate("document.getElementById('probe').remove(); document.getElementById('probe2').remove()")
        # Le message de console du fetch bloqué arrive de façon asynchrone ; sous Firefox, il est parfois arrivé après le
        # csp.clear() et a fait échouer « aucune erreur JavaScript pendant le parcours » (CI du 8 décembre 2026, PCA).
        # On attend donc qu'il soit arrivé (2 s au plus) avant de vider la liste des violations attendues.
        for _ in range(40):
            if any('connect-src' in m for m in csp):
                break
            pg.wait_for_timeout(50)
        check('CSP : la requête bloquée est signalée (connect-src)', any('connect-src' in m for m in csp), csp)
        csp.clear()
        check('nouveau projet en lissage par défaut', pg.input_value('#leveling-mode') == 'smooth')
        check('projet initial : tâche A de 10 jours', pg.inner_text('#task-rows tr[data-id="A"]').count('10 j') == 1)
        axe_check(pg, 'vue principale')

        # ── Mise en page de la vue principale (EF-108 à EF-111) ──────────────────────────────
        def list_w(): return pg.evaluate("document.getElementById('list').getBoundingClientRect().width")
        def drag_by(sel, dx):
            bx = pg.locator(sel).bounding_box(); x = bx['x'] + bx['width'] / 2; y = bx['y'] + min(bx['height'] / 2, 20)
            # Arrivée bornée à la fenêtre : Firefox piloté par Playwright ne transmet pas un pointeur hors de la page.
            x1 = max(2, min(pg.evaluate('innerWidth') - 2, x + dx))
            pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x1, y, steps=6); pg.mouse.up()
        w0 = list_w()
        drag_by('#splitter', 120)
        check('séparateur : glisser élargit la liste de 120 px', abs(list_w() - w0 - 120) <= 2, (w0, list_w()))
        pg.locator('#splitter').focus()
        pg.keyboard.press('ArrowLeft')
        check('séparateur : flèche gauche rétrécit de 20 px, valeur annoncée à jour', abs(list_w() - (w0 + 100)) <= 2 and abs(int(pg.get_attribute('#splitter', 'aria-valuenow')) - list_w()) <= 1, (list_w(), pg.get_attribute('#splitter', 'aria-valuenow')))
        pg.keyboard.press('Home')
        check('séparateur : Début rétablit la largeur automatique', abs(list_w() - w0) <= 2)
        drag_by('#splitter', -2000)
        check('séparateur : largeur minimale de la liste respectée (200 px)', abs(list_w() - 200) <= 2, list_w())
        pg.dblclick('#splitter')
        check('séparateur : double-clic rétablit', abs(list_w() - w0) <= 2)
        nm0 = pg.evaluate("document.querySelector('#tasks-table thead th:nth-child(2)').getBoundingClientRect().width")
        drag_by('#tasks-table .col-resize[data-col="name"]', 400)
        nm1 = pg.evaluate("document.querySelector('#tasks-table thead th:nth-child(2)').getBoundingClientRect().width")
        check('colonne : la largeur du nom dépasse l\'ancien maximum de 400 px', nm1 > 400, (nm0, nm1))
        pg.dblclick('#tasks-table .col-resize[data-col="name"]')
        nm2 = pg.evaluate("document.querySelector('#tasks-table thead th:nth-child(2)').getBoundingClientRect().width")
        check('colonne : double-clic sur la poignée rétablit la largeur par défaut de la colonne', abs(nm2 - 310) <= 2, nm2)
        open_disc(pg, '#btn-cols-menu'); pg.click('button[data-click="resetColumns"]')
        # Colonnes figées : liste étroite, défilement horizontal, le nom reste en place.
        drag_by('#splitter', -(w0 - 300))
        open_disc(pg, '#btn-cols-menu'); pg.select_option('#freeze-cols', '2')
        pg.evaluate("document.getElementById('list').scrollLeft = 150")
        pos = pg.evaluate("""() => { const l = document.getElementById('list').getBoundingClientRect(); const id = document.querySelector('#task-rows tr[data-id] td:nth-child(1)').getBoundingClientRect(); const nm = document.querySelector('#task-rows tr[data-id] td:nth-child(2)').getBoundingClientRect(); const dur = document.querySelector('#task-rows tr[data-id] td:nth-child(3)').getBoundingClientRect(); return { l: l.left, id: id.left, idw: id.width, nm: nm.left, dur: dur.left }; }""")
        check('colonnes figées : identifiant et nom restent à gauche pendant le défilement', abs(pos['id'] - pos['l']) <= 2 and abs(pos['nm'] - (pos['l'] + pos['idw'])) <= 2, pos)
        check('colonnes figées : les autres colonnes défilent', pos['dur'] < pos['l'] + pos['idw'] + 120, pos)
        open_disc(pg, '#btn-cols-menu'); pg.select_option('#freeze-cols', '0')
        pos2 = pg.evaluate("document.querySelector('#task-rows tr[data-id] td:nth-child(1)').getBoundingClientRect().left - document.getElementById('list').getBoundingClientRect().left")
        check('colonnes non figées : l\'identifiant défile', pos2 < -100, pos2)
        pg.dblclick('#splitter')
        # Légende fixée en bas de la fenêtre (EF-155) : vue normale, toujours dépliée, sans défilement de la page.
        LEG = """() => { const l = document.getElementById('legend').getBoundingClientRect(), p = document.getElementById('planner').getBoundingClientRect();
          const b = document.getElementById('btn-legend');
          return { bottom: Math.round(l.bottom), vh: innerHeight, scroll: document.documentElement.scrollHeight - innerHeight, gap: Math.round(l.top - p.bottom),
            body: !document.getElementById('legend-body').hidden, btn: b.getClientRects().length > 0, exp: b.getAttribute('aria-expanded'),
            ptop: Math.round(p.top), pw: Math.round(p.width), title: document.getElementById('legend-title').innerText.trim(),
            ttop: Math.round(document.getElementById('legend-title').getBoundingClientRect().top - l.top) }; }"""
        leg = pg.evaluate(LEG)
        check('EF-155 : légende en bas de la fenêtre, page sans défilement', abs(leg['bottom'] - leg['vh']) <= 1 and leg['scroll'] <= 1, leg)
        check("EF-155 : le planning occupe la hauteur jusqu'à la légende (seule la barre réglable les sépare)", 0 <= leg['gap'] <= 12, leg)
        check('EF-155 : vue normale, légende dépliée et sans bouton de repli', leg['body'] and not leg['btn'], leg)
        check('EF-155 : vue normale, titre « Légende » visible en haut de la légende (repérable)', leg['title'] == 'Légende' and 0 <= leg['ttop'] <= 16, leg)
        nm = pg.evaluate("[...document.querySelectorAll('#legend, #legend-body')].map(e => e.getAttribute('aria-labelledby'))")
        check('EF-155 : la légende et sa zone qui défile sont nommées par le titre « Légende »', nm == ['legend-title', 'legend-title'], nm)
        # Barre réglable entre le planning et la légende (EF-157, A.9 ligne 6).
        HB = """() => { const l = document.getElementById('legend').getBoundingClientRect(), p = document.getElementById('planner').getBoundingClientRect();
          const s = document.getElementById('legend-splitter'), r = s.getBoundingClientRect(), b = document.getElementById('legend-body');
          return { leg: Math.round(l.height), lb: Math.round(l.bottom), ph: Math.round(p.height), vh: innerHeight,
            page: document.documentElement.scrollHeight - innerHeight, shown: s.getClientRects().length > 0,
            between: r.top >= p.bottom - 1 && r.bottom <= l.top + 1, now: Number(s.getAttribute('aria-valuenow')),
            min: Number(s.getAttribute('aria-valuemin')), max: Number(s.getAttribute('aria-valuemax')),
            over: b.scrollHeight > b.clientHeight + 1, tab: b.hasAttribute('tabindex'), sized: document.getElementById('legend').classList.contains('legend-sized') }; }"""
        def drag_y(sel, dy):
            # Arrivée bornée à la fenêtre : Firefox piloté par Playwright ne transmet pas un pointeur hors de la page.
            bx = pg.locator(sel).bounding_box(); x = bx['x'] + min(bx['width'] / 2, 300); y = bx['y'] + bx['height'] / 2
            y1 = max(2, min(pg.evaluate('innerHeight') - 2, y + dy))
            pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, y1, steps=6); pg.mouse.up()
        sep = pg.locator('#legend-splitter')
        check('EF-157 : barre horizontale nommée (role=separator, aria-orientation, aria-controls)',
              sep.get_attribute('role') == 'separator' and sep.get_attribute('aria-orientation') == 'horizontal'
              and sep.get_attribute('aria-controls') == 'legend' and 'légende' in (sep.get_attribute('aria-label') or '').lower(), sep.get_attribute('aria-label'))
        h0 = pg.evaluate(HB)
        check('EF-157 : la barre est entre le planning et la légende', h0['shown'] and h0['between'] and not h0['sized'], h0)
        drag_y('#legend-splitter', -100)
        h1 = pg.evaluate(HB)
        check('EF-157 : tirer la barre vers le haut agrandit la légende de 100 px, toujours en bas, sans défilement de page',
              abs(h1['leg'] - h0['leg'] - 100) <= 2 and abs(h1['lb'] - h1['vh']) <= 1 and h1['page'] <= 1 and h1['sized'], (h0, h1))
        sep.focus(); pg.keyboard.press('ArrowDown')
        h2 = pg.evaluate(HB)
        check('EF-157 : flèche bas réduit la légende de 20 px, valeur annoncée à jour', abs(h2['leg'] - (h1['leg'] - 20)) <= 1 and abs(h2['now'] - h2['leg']) <= 1, h2)
        check('EF-157 : la valeur annoncée porte son unité (aria-valuetext « … pixels »)', sep.get_attribute('aria-valuetext') == f"{h2['now']} pixels", sep.get_attribute('aria-valuetext'))
        pg.keyboard.press('Shift+ArrowUp')
        check('EF-157 : Maj + flèche haut agrandit de 100 px', abs(pg.evaluate(HB)['leg'] - (h2['leg'] + 100)) <= 1)
        pg.keyboard.press('Home')
        h3 = pg.evaluate(HB)
        check('EF-157 : Début rétablit la hauteur automatique', abs(h3['leg'] - h0['leg']) <= 1 and not h3['sized'], h3)
        drag_y('#legend-splitter', -3000)
        h4 = pg.evaluate(HB)
        check('EF-157 : garde-fou haut, le planning garde au moins 200 px', 199 <= h4['ph'] <= 202 and h4['page'] <= 1 and abs(h4['now'] - h4['max']) <= 1, h4)
        drag_y('#legend-splitter', 3000); pg.wait_for_timeout(50)
        sep.focus(); h5 = pg.evaluate(HB)
        check('EF-157 : garde-fou bas, la légende garde une ligne et défile dans sa zone, atteignable au clavier',
              h5['leg'] == h5['min'] and 30 <= h5['leg'] <= 60 and h5['over'] and h5['tab'] and abs(h5['lb'] - h5['vh']) <= 1, h5)
        axe_check(pg, 'vue principale, barre planning / légende réglée')
        drag_y('#legend-splitter', -20); hsz = pg.evaluate(HB); hs = hsz['leg']
        pg.click('#btn-full'); pg.wait_for_timeout(50)
        hf = pg.evaluate(HB)
        check('EF-157 : en plein écran, la barre est masquée et la légende suit EF-155 (hauteur de son contenu)', hsz['over'] and not hf['shown'] and not hf['over'] and hf['leg'] > hs, (hsz, hf))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(50)
        check('EF-157 : à la sortie du plein écran, la hauteur choisie est rendue (réglage de la session)', abs(pg.evaluate(HB)['leg'] - hs) <= 1)
        pg.dblclick('#legend-splitter')
        h6 = pg.evaluate(HB)
        check('EF-157 : double-clic rétablit la hauteur automatique', abs(h6['leg'] - h0['leg']) <= 1 and not h6['sized'], h6)
        # Trois barres par thème (EF-156) : groupes nommés, ordre du DOM = ordre visuel, listes dépliantes au clavier.
        groups = pg.evaluate("""() => [...document.querySelectorAll('header.topbar [role=group], #viewbar [role=group]')].map(g => {
          const r = g.getBoundingClientRect(), lb = g.getAttribute('aria-labelledby');
          return { name: g.getAttribute('aria-label') || (lb && document.getElementById(lb).textContent) || '', top: Math.round(r.top), left: Math.round(r.left), mid: Math.round(r.top + r.height / 2) }; })""")
        names = [g['name'] for g in groups]
        check('EF-156 : groupes nommés dans l\'ordre des barres', len(names) == 10 and names[8].startswith('Zoom')
              and names[:8] + names[9:] == ['Historique', 'Préférences', 'Créer', 'Projet', 'Suivi', 'Charge', 'Rechercher et filtrer', 'Afficher', 'Liste des tâches'], names)
        # Une rangée se reconnaît à son milieu : les groupes y sont centrés et n'ont pas tous la même hauteur (WebKit).
        ordered = all(b['mid'] > a['mid'] + 2 or (abs(b['mid'] - a['mid']) <= 2 and b['left'] > a['left']) for a, b in zip(groups, groups[1:]))
        check('EF-156 : l\'ordre du DOM suit l\'ordre visuel (WCAG 2.4.3)', ordered, groups)
        check('EF-156 : plus de barre d\'outils unique (ni nav ni role=toolbar)', pg.locator('header nav, [role=toolbar]').count() == 0)
        pg.focus('#project-start'); seq = []
        for _ in range(12):
            pg.keyboard.press('Tab'); seq.append(pg.evaluate("document.activeElement.id || document.activeElement.dataset.click || ''"))
            if seq[-1] == 'btn-help': break
        tail = [x for x in seq if x in ('btn-undo', 'btn-redo', 'btn-file', 'btn-theme', 'btn-lang', 'btn-settings', 'btn-help')]
        check('EF-156 : ordre de tabulation de la barre du projet (Annuler, Rétablir, Fichier, Thème, Langue, ⚙, ?)',
              tail[-5:] == ['btn-file', 'btn-theme', 'btn-lang', 'btn-settings', 'btn-help'] and 'newProject' not in seq, seq)
        pg.focus('#btn-file'); pg.keyboard.press('Enter')
        st = pg.evaluate("({ exp: document.getElementById('btn-file').getAttribute('aria-expanded'), shown: !document.getElementById('file-menu').hidden })")
        check('EF-156 : Entrée déplie « Fichier » (aria-expanded=true)', st['exp'] == 'true' and st['shown'], st)
        axe_check(pg, 'vue principale, liste « Fichier » dépliée')
        pg.keyboard.press('Tab')
        check('EF-156 : Tab entre dans la liste (Nouveau)', pg.evaluate("document.activeElement.dataset.click") == 'newProject')
        pg.keyboard.press('Escape')
        st = pg.evaluate("({ exp: document.getElementById('btn-file').getAttribute('aria-expanded'), hidden: document.getElementById('file-menu').hidden, focus: document.activeElement.id, full: document.body.classList.contains('planner-full') })")
        check('EF-156 : Échap replie la liste et rend le focus à « Fichier »', st['exp'] == 'false' and st['hidden'] and st['focus'] == 'btn-file' and not st['full'], st)
        pg.keyboard.press('Enter'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab')
        pg.keyboard.press('Enter'); pg.wait_for_selector('dialog[open]')
        check('EF-156 : « Exporter » choisi au clavier ouvre sa fenêtre, la liste se replie', pg.is_hidden('#file-menu'))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
        check('EF-156 : la fenêtre fermée rend le focus à « Fichier »', pg.evaluate('document.activeElement.id') == 'btn-file')
        pg.focus('#btn-cols-menu'); pg.keyboard.press('Space')
        check('EF-156 : Espace déplie « Colonnes »', pg.get_attribute('#btn-cols-menu', 'aria-expanded') == 'true' and pg.is_visible('#freeze-cols'))
        pg.keyboard.press('Tab')
        check('EF-156 : Tab mène au choix « Figer »', pg.evaluate('document.activeElement.id') == 'freeze-cols')
        pg.keyboard.press('Escape')
        check('EF-156 : Échap replie « Colonnes » et rend le focus', pg.is_hidden('#cols-menu') and pg.evaluate('document.activeElement.id') == 'btn-cols-menu')
        open_disc(pg, '#btn-cols-menu'); pg.click('#kpis')
        check('EF-156 : un clic au-dehors replie la liste', pg.is_hidden('#cols-menu') and pg.get_attribute('#btn-cols-menu', 'aria-expanded') == 'false')
        open_disc(pg, '#btn-file'); open_disc(pg, '#btn-cols-menu')
        check('EF-156 : une seule liste dépliée à la fois', pg.is_hidden('#file-menu') and pg.is_visible('#cols-menu'))
        pg.keyboard.press('Escape')
        sc = pg.evaluate("[...document.querySelectorAll('#btn-undo, #btn-redo, #search, #btn-full, #viewbar [data-click=zoom]:not([data-arg=\"0\"]), [data-click=openLibrary]')].every(b => b.hasAttribute('aria-keyshortcuts'))")
        check('EF-156 : raccourcis annoncés conservés (aria-keyshortcuts)', sc)
        rows = pg.locator('#task-rows button.select')
        if rows.count() >= 2:
            rows.nth(0).click(); rows.nth(1).click(modifiers=['Control']); pg.wait_for_timeout(100)
            sb = pg.evaluate(LEG)
            check('EF-156 : la barre de sélection ne pousse pas la légende hors de la fenêtre', not pg.is_hidden('#selbar') and abs(sb['bottom'] - sb['vh']) <= 1 and sb['scroll'] <= 1, sb)
            pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
        # Plein écran du Gantt
        pg.click('#btn-full')
        full = pg.evaluate("""() => { const p = document.getElementById('planner').getBoundingClientRect(); return { w: p.width, top: p.top, inert: document.querySelector('header.topbar').inert, focus: document.activeElement.id, pressed: document.getElementById('btn-full').getAttribute('aria-pressed') }; }""")
        check('plein écran : le planning couvre la largeur de la fenêtre depuis le haut', abs(full['top']) <= 1 and abs(full['w'] - pg.evaluate('innerWidth')) <= 1, full)
        leg = pg.evaluate(LEG)
        check('EF-155 : plein écran, légende visible en bas, bouton « Légende » déplié', abs(leg['bottom'] - leg['vh']) <= 1 and leg['body'] and leg['btn'] and leg['exp'] == 'true', leg)
        pg.click('#btn-legend')
        leg2 = pg.evaluate(LEG)
        check("EF-155 : plein écran, la légende se replie (aria-expanded=false) et le planning s'agrandit",
              not leg2['body'] and leg2['exp'] == 'false' and abs(leg2['bottom'] - leg2['vh']) <= 1, leg2)
        pg.focus('#btn-legend')   # Safari / WebKit ne donne pas le focus à un bouton cliqué
        pg.keyboard.press('Enter')
        check('EF-155 : la légende se déplie au clavier', pg.evaluate("document.getElementById('btn-legend').getAttribute('aria-expanded')") == 'true')
        pg.click('#btn-legend')
        check('plein écran : reste de la page inerte, focus sur « Quitter », bouton enfoncé', full['inert'] and full['focus'] == 'btn-full-exit' and full['pressed'] == 'true', full)
        axe_check(pg, 'plein écran du Gantt')
        pg.click('#full-bar button[data-arg="1"]')
        check('plein écran : le zoom reste accessible', '120' in pg.inner_text('#zoom-level') or pg.evaluate("document.getElementById('zoom-level').textContent").count('120') == 1)
        pg.keyboard.press('Escape')
        back = pg.evaluate("({ cls: document.body.classList.contains('planner-full'), inert: document.querySelector('header.topbar').inert, focus: document.activeElement.id, bar: document.getElementById('full-bar').hidden })")
        check('plein écran : Échap quitte et rend le focus au bouton', not back['cls'] and not back['inert'] and back['focus'] == 'btn-full' and back['bar'], back)
        leg = pg.evaluate(LEG)
        check('EF-155 : hors plein écran, la légende repliée redevient dépliée', leg['body'] and leg['exp'] == 'true' and not leg['btn'], leg)
        pg.click('button[data-arg="0"][data-click="zoom"]')

        def import_file(name):
            pg.set_input_files('#file-input', files[name])
            pg.wait_for_selector('dialog[open]')

        def dialog_text():
            return pg.inner_text('dialog[open]')

        def close_dialog(button='Annuler'):
            # Plusieurs fenêtres peuvent s'empiler : on agit sur la dernière ouverte.
            pg.locator('dialog[open]').last.locator(f'button:has-text("{button}")').first.click()
            pg.wait_for_timeout(100)

        def replace_project():
            # EF-52 : remplacer un projet modifié demande une confirmation de plus.
            close_dialog('Remplacer le projet ouvert')
            if pg.query_selector('dialog[open] button:has-text("Remplacer le projet ouvert")'):
                close_dialog('Remplacer le projet ouvert')

        # ── Import refusé : projet intact ────────────────────────────────────────────────────
        before = pg.inner_text('#task-rows')
        for name, expected in [('badid.json', 'identifiant invalide'), ('badcolor.json', 'couleur'), ('cycle.json', 'Boucle de dépendances : A → B → A'),
                               ('huge.json', 'trop volumineux')]:
            import_file(name)
            txt = dialog_text()
            check(f'import refusé : {name}', expected in txt, txt)
            close_dialog('Valider')
        check('après refus, le projet ouvert est intact', pg.inner_text('#task-rows') == before)

        # ── Import malveillant : affiché comme du texte ──────────────────────────────────────
        import_file('evil.json')
        axe_check(pg, "fenêtre d'aperçu d'import")
        replace_project()
        pg.wait_for_timeout(200)
        pg.hover('.bar'); pg.click('.bar'); pg.wait_for_timeout(100)
        pg.keyboard.press('Escape')
        check('import malveillant : aucun code exécuté', not pg.evaluate('window.__xss'), pg.evaluate('window.__xss'))
        check('import malveillant : le nom est affiché tel quel', xss(3) in pg.inner_text('#task-rows'))
        check('import malveillant : aucune balise injectée', pg.evaluate("document.querySelectorAll('img, svg:not(.g-links)').length") == 0)

        # ── Parcours : import, ajout au clavier, édition, dépendance, boucle ─────────────────
        import_file('ok.json')
        replace_project()
        check('B suit A : B du 12/01 au 14/01', 'du lun. 12 janv. 2026 au mer. 14 janv. 2026' in pg.get_attribute('.bar >> nth=1', 'aria-label'))
        pg.focus('button:has-text("+ Tâche")'); pg.keyboard.press('Enter')
        pg.wait_for_selector('#editor:not([hidden])')
        check("ajout : l'édition s'ouvre sur la nouvelle tâche C", pg.inner_text('#editor-title') == 'Modifier C')
        pg.fill('#f-name', 'Tests')
        pg.fill('#f-dur', '0')
        pg.keyboard.press('Enter')
        check('durée 0 refusée avec un message précis', 'Durée (jours ouvrés) : entier de 1 à 3 650.' in pg.inner_text('#f-dur-err') and pg.evaluate("document.activeElement.id") == 'f-dur')
        pg.fill('#f-dur', '2')
        pg.select_option('#dep-pick', 'B'); pg.click('button:has-text("Ajouter le prédécesseur")')
        pg.click('#editor button[type=submit]')
        pg.wait_for_timeout(100)
        row_c = pg.inner_text('#task-rows tr[data-id="C"]')
        check('C enregistrée : 2 j, dépend de B', '2 j' in row_c and 'B' in row_c, row_c)
        check('C du 15/01 au 16/01', 'du jeu. 15 janv. 2026 au ven. 16 janv. 2026' in pg.get_attribute('.bar[data-arg="C"]', 'aria-label'))
        check('chemin critique A → B → C', 'A → B → C' in pg.inner_text('#kpis'))
        # Boucle : A dépend de C
        pg.click('#task-rows button.select:has-text("Conception")')
        pg.select_option('#dep-pick', 'C'); pg.click('button:has-text("Ajouter le prédécesseur")')
        check('boucle refusée : message RG-09', 'Cette dépendance créerait la boucle' in pg.inner_text('#deps-err'), pg.inner_text('#deps-err'))
        axe_check(pg, "panneau d'édition")
        pg.keyboard.press('Escape')
        check('Échap ferme l\'édition sans rien changer', pg.is_hidden('#editor'))

        # ── Annuler / rétablir ───────────────────────────────────────────────────────────────
        pg.click('#btn-undo')
        check('annuler retire la tâche C', pg.query_selector('#task-rows tr[data-id="C"] td:nth-child(8)') is None or 'B' not in pg.inner_text('#task-rows tr[data-id="C"]'))
        pg.click('#btn-redo')
        check('rétablir remet le lien de C', 'B' in pg.inner_text('#task-rows tr[data-id="C"]'))

        # ── Conflit de ressource ─────────────────────────────────────────────────────────────
        import_file('conflict.json')
        replace_project()
        check('badge « 1 conflit »', pg.inner_text('#btn-alerts') == '1 conflit')
        check('bandeau : Alice à 200 %', 'Alice est à 200 % du 07/01 au 09/01 (A, B)' in pg.inner_text('#alerts'), pg.inner_text('#alerts'))
        check('conflit signalé en texte sur la ligne', 'en conflit' in pg.inner_text('#task-rows tr[data-id="B"]'))

        # ── Résolution des conflits (EF-31) ─────────────────────────────────────────────────
        pg.click('#btn-resolve')
        pg.wait_for_selector('#rsv-win')
        txt = pg.inner_text('#rsv-win')
        check('résoudre : propositions simulées', 'Déplacer la date imposée de B au lun. 12 janv. 2026' in txt and 'aucun conflit restant ; fin repoussée de 3 jours' in txt, txt)
        axe_check(pg, 'fenêtre Résoudre les conflits')
        pg.click('#rsv-win button:has-text("Appliquer") >> nth=0')
        pg.wait_for_timeout(100)
        check('résoudre : conflit corrigé', 'Aucun conflit' in pg.inner_text('#rsv-win') and pg.is_hidden('#btn-alerts'))
        close_dialog('Fermer')
        pg.click('#btn-undo')
        check('résoudre : la correction s\'annule', pg.inner_text('#btn-alerts') == '1 conflit')

        # ── Modes de gestion de la charge (RG-08, RG-33) ───────────────────────────────────
        import_file('level.json')
        replace_project()
        check('nivellement : décalage affiché sur la ligne', '3 j de décalage (Alice : surcharge)' in pg.inner_text('#task-rows tr[data-id="B"]'), pg.inner_text('#task-rows tr[data-id="B"]'))
        pg.click('#task-rows button.select:has-text("Revue")')
        check("nivellement : expliqué dans l'édition", 'Sans ce décalage, elle commencerait le lun. 05 janv. 2026' in pg.inner_text('#edit-shift'))
        pg.keyboard.press('Escape')
        pg.select_option('#leveling-mode', 'off')
        check('sans nivellement : le chevauchement devient un conflit', pg.inner_text('#btn-alerts') == '1 conflit')
        pg.select_option('#leveling-mode', 'smooth')
        check('lissage sans marge : conflit et alerte « non lissée »', pg.inner_text('#btn-alerts') == '1 conflit' and "n'est pas lissée" in pg.inner_text('#alerts'), pg.inner_text('#alerts'))
        pg.click('#btn-resolve')
        pg.wait_for_selector('#rsv-win')
        check('proposition globale : nivellement automatique', 'Passer le projet en nivellement automatique' in pg.inner_text('#rsv-win'))
        check("arbitrage proposé : A avant B, avec son effet", 'Arbitrer : faire passer A avant B (lien fin-début A → B)' in pg.inner_text('#rsv-win'), pg.inner_text('#rsv-win'))
        pg.click('#rsv-win section:has-text("Pour tout le projet") button')
        check('nivellement rétabli : plus de conflit', pg.input_value('#leveling-mode') == 'level' and pg.is_hidden('#btn-alerts'))
        close_dialog('Fermer')
        import_file('conflict.json')
        replace_project()

        # ── Baselines, flèches, infobulle, tableau de bord ─────────────────────────────────
        import_file('ok.json')
        replace_project()
        check('flèches de liens affichées (Liens : ON)', pg.locator('.g-links .link').count() == 1 and pg.get_attribute('#btn-links', 'aria-pressed') == 'true')
        pg.click('#btn-links')
        check('Liens : OFF masque les flèches', pg.locator('.g-links').count() == 0)
        pg.click('#btn-links')
        pg.focus('.bar[data-arg="B"]')
        tip = pg.inner_text('#tooltip')
        check('infobulle au focus clavier', pg.is_visible('#tooltip') and 'Réalisation' in tip and 'Prédécesseurs : A' in tip, tip)
        pg.keyboard.press('Escape')
        check('Échap ferme l\'infobulle', pg.is_hidden('#tooltip'))
        pg.click('button[data-click="openBaselines"]')
        pg.wait_for_selector('#bl-win')
        pg.click('#bl-win button:has-text("Capturer une baseline")')
        check('baseline capturée', 'Baseline 1' in pg.eval_on_selector_all('#bl-win input[type=text]', 'els => els.map(e => e.value).join()'))
        axe_check(pg, 'fenêtre Baselines')
        close_dialog('Fermer')
        check('barres de baseline sur le Gantt', pg.locator('.g-body .bl').count() == 2)
        check('baseline dans le nom accessible de la barre', 'baseline Baseline 1' in pg.get_attribute('.bar[data-arg="A"]', 'aria-label'))
        pg.click('button[data-click="openDashboard"]')
        pg.wait_for_selector('#dash-win')
        dash = pg.inner_text('#dash-win')
        check('tableau de bord : indicateurs', 'Avancement global' in dash and 'Tâches terminées' in dash)
        check('courbe en S : SVG titré et décrit', pg.locator('svg.scurve > title').count() == 1 and pg.locator('svg.scurve polyline.planned').count() == 1)
        pg.click('#dash-win button:has-text("Afficher les valeurs")')
        check('équivalent texte de la courbe', pg.locator('#sc-values tbody tr').count() >= 2 and pg.get_attribute('[data-click="dashValues"]', 'aria-expanded') == 'true')
        pg.focus('#dash-win .chart-box'); pg.keyboard.press('ArrowRight')
        check('courbe parcourue au clavier', 'Prévu' in pg.inner_text('#dash-win .chart-tip'))
        pg.select_option('#dash-bl', label='Baseline 1')
        check('colonne Écart vs baseline', 'Écart vs baseline' in pg.inner_text('#tracking thead'))
        pg.click('#tracking button.sort:has-text("Activité")')
        check('tri des colonnes (aria-sort)', pg.locator('#tracking th[aria-sort="ascending"]').count() == 1)
        axe_check(pg, 'tableau de bord')
        close_dialog('Fermer')
        import_file('conflict.json')
        replace_project()

        # ── Calendrier, fiche de ressource (EF-69, EF-71) ─────────────────────────────────
        import_file('ok.json')
        replace_project()
        pg.click('button[data-click="openCalendar"]')
        pg.wait_for_selector('#cal-win')
        check('calendrier : aperçu de janvier 2026 avec le 1er janvier férié', 'janv. 2026' in pg.inner_text('#cal-month') and pg.locator('#cal-win td.holiday').count() >= 1)
        pg.fill('#cal-off-from', '2026-01-07'); pg.fill('#cal-off-label', 'Pont'); pg.click('#cal-win button:has-text("Ajouter le jour chômé")')
        check('calendrier : jour chômé ajouté', 'Pont' in pg.inner_text('#cal-win'))
        axe_check(pg, 'fenêtre Calendrier')
        # Croix de fermeture (EF-107) : calendrier modifié -> confirmation ; « Continuer la saisie » garde la saisie
        check('croix : bouton « Fermer » nommé, en haut à droite de la fenêtre', pg.locator('dialog[open] button.dlg-x').get_attribute('aria-label') == 'Fermer')
        pg.click('dialog[open] button.dlg-x')
        pg.wait_for_selector('dialog[open]:has-text("Fermer sans enregistrer ?")')
        axe_check(pg, 'confirmation de fermeture')
        check('croix : la confirmation propose de continuer la saisie par défaut', pg.evaluate("document.activeElement.textContent") == 'Continuer la saisie')
        pg.click('dialog[open] button:has-text("Continuer la saisie")')
        check('croix : saisie gardée après « Continuer la saisie »', pg.locator('dialog[open]').count() == 1 and 'Pont' in pg.inner_text('#cal-win'))
        pg.keyboard.press('Escape')
        pg.wait_for_selector('dialog[open]:has-text("Fermer sans enregistrer ?")')
        pg.click('dialog[open] button:has-text("Continuer la saisie")')
        check('Échap demande aussi confirmation quand la saisie serait perdue', pg.locator('dialog[open]').count() == 1)
        pg.click('dialog[open] button:has-text("Enregistrer")')
        check('calendrier : A décalée d\'un jour (fin le 12/01)', 'au lun. 12 janv. 2026' in pg.get_attribute('.bar[data-arg="A"]', 'aria-label'))
        pg.click('#btn-undo')
        pg.click('button:has-text("Ressources")')
        pg.click('#res-win button:has-text("Fiche Alice")')
        pg.wait_for_selector('#rs-win')
        check('fiche : tâches et charge', 'Charge totale : 8 jours-personne.' in pg.inner_text('#rs-win'), pg.inner_text('#rs-win'))
        pg.fill('#rs-from', '2026-01-05'); pg.fill('#rs-to', '2026-01-06'); pg.fill('#rs-label', 'Congés')
        pg.click('#rs-win button:has-text("Ajouter l\'absence")')
        check('fiche : absence ajoutée', 'Congés' in pg.inner_text('#rs-win'))
        pg.fill('#rs-cap', '50'); pg.dispatch_event('#rs-cap', 'change')
        check('fiche : capacité trop basse refusée avec le nom de la tâche', 'la tâche A Conception est affectée à 100 %' in pg.inner_text('#rs-err'), pg.inner_text('#rs-err'))
        axe_check(pg, 'fiche de ressource')
        close_dialog('Fermer'); close_dialog('Fermer')
        # Lissage (défaut) : A est critique, sans marge ; l'absence devient un conflit à arbitrer.
        check('absence en lissage : conflit signalé', 'Alice : absence du 05/01 au 06/01 pendant A' in pg.inner_text('#alerts'), pg.inner_text('#alerts'))
        pg.select_option('#leveling-mode', 'level')
        check('absence en nivellement : A commence après les congés (07/01)', 'du mer. 07 janv. 2026' in pg.get_attribute('.bar[data-arg="A"]', 'aria-label'))

        # ── Recherche, filtres, regroupement, raccourcis (EF-78, EF-80, EF-84 à EF-86) ────
        pg.keyboard.press('Escape')
        pg.click('main'); pg.keyboard.press('/')
        check('« / » place le focus dans la recherche', pg.evaluate("document.activeElement.id") == 'search')
        pg.keyboard.type('realisation')
        pg.wait_for_timeout(250)
        check('recherche sans accents : 1 résultat', pg.inner_text('#view-count') == '1 résultat' and pg.locator('#task-rows tr[data-id]').count() == 1)
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(50)
        check('Échap vide la recherche', pg.locator('#task-rows tr[data-id]').count() == 2)
        pg.click('#btn-filters')
        pg.check('#filters-panel input[data-arg="status:late"]')
        check('filtre par statut : 1 sur 2, pastille', pg.inner_text('#view-count') == '1 sur 2' and 'Statut : En retard' in pg.inner_text('#view-chips'), pg.inner_text('#view-count'))
        check('chiffres du projet entier signalés', 'projet entier' in pg.inner_text('#kpis'))
        axe_check(pg, 'panneau des filtres')
        pg.click('#view-chips button.chip')
        check('pastille retirée : plus de filtre', pg.inner_text('#view-count') == '')
        pg.click('#btn-filters')
        pg.select_option('#group-by', 'res')
        check('regroupement par ressource : en-tête avec totaux', 'Alice — 2 élément(s), 8 j' in pg.inner_text('#task-rows'), pg.inner_text('#task-rows'))
        pg.select_option('#group-by', '')
        pg.click('#task-rows button.select:has-text("Conception")'); pg.keyboard.press('Escape')
        pg.focus('#task-rows button.select:has-text("Conception")')
        pg.keyboard.press('Control+d')
        check('Ctrl + D duplique la tâche', 'Conception (copie)' in pg.inner_text('#task-rows'))
        pg.keyboard.press('Alt+ArrowRight')
        check('Alt + → impose la date suivante', '📌' in pg.inner_text('#task-rows tr[data-id="C"]'), pg.inner_text('#task-rows'))
        pg.keyboard.press('Alt+Shift+ArrowRight')
        check('Alt + Maj + → allonge d\'un jour', '6 j' in pg.inner_text('#task-rows tr[data-id="C"]'))
        import_file('conflict.json')
        replace_project()

        # ── Lot A : sélection multiple, hiérarchie, gestes, commentaires ───────────────────
        import_file('edit.json')
        replace_project()
        pg.click('#task-rows button.select:has-text("Charlie")', modifiers=['Control'])
        pg.click('#task-rows button.select:has-text("Delta")', modifiers=['Control'])
        check('Ctrl + clic : barre de sélection « 2 tâches sélectionnées »', '2 tâches sélectionnées' in pg.inner_text('#selbar'))
        # A-55 (15/10/2026) : Suppr agit sur la sélection explicite ; la ligne qui a le focus sans être sélectionnée n'est jamais visée à sa place.
        pg.focus('#task-rows button.select:has-text("Alpha")'); pg.keyboard.press('Delete')
        atxt = dialog_text()
        check('A-55 : Suppr avec le focus hors de la sélection vise la sélection (Charlie, Delta), pas la ligne au focus (Alpha)',
              'Charlie' in atxt and 'Delta' in atxt and 'Alpha' not in atxt and '2 éléments' in atxt, atxt)
        close_dialog('Annuler')
        check('A-55 : après « Annuler », la sélection et les tâches sont intactes',
              '2 tâches sélectionnées' in pg.inner_text('#selbar') and pg.locator('#task-rows tr[data-id="A"]').count() == 1)
        pg.click('#selbar button:has-text("Modifier en masse")')
        pg.select_option('#bk-res-mode', 'add'); pg.select_option('#bk-res', label='Bob'); pg.fill('#bk-units', '50'); pg.fill('#bk-tag-add', 'lot2')
        axe_check(pg, 'modification en masse')
        close_dialog('Appliquer')
        check('modification en masse : Bob 50 % sur C et D', 'Bob 50 %' in pg.inner_text('#task-rows tr[data-id="C"]') and 'Bob 50 %' in pg.inner_text('#task-rows tr[data-id="D"]'))
        pg.click('#selbar button:has-text("Regrouper sous une récapitulative")')
        pg.keyboard.press('Escape')
        check('regrouper : récapitulative E créée au-dessus de C et D', pg.locator('#task-rows tr.summary[data-id="E"]').count() == 1 and pg.evaluate("[...document.querySelectorAll('#task-rows tr[data-id]')].map(r => r.dataset.id).join()") == 'A,B,E,C,D')
        pg.click('#task-rows button.select:has-text("Delta")'); pg.keyboard.press('Escape')
        pg.focus('#task-rows button.select:has-text("Delta")')
        pg.keyboard.press('Control+Shift+ArrowLeft')
        check('Ctrl + Maj + ← : D remonte au premier niveau', pg.evaluate("document.querySelector('#task-rows tr[data-id=\"D\"] td.name').style.getPropertyValue('--depth')") == '0')
        pg.keyboard.press('Control+Shift+ArrowRight')
        check('Ctrl + Maj + → : D rentre dans E', pg.evaluate("document.querySelector('#task-rows tr[data-id=\"D\"] td.name').style.getPropertyValue('--depth')") == '1')
        pg.click('#task-rows button.select:has-text("Nouvelle récapitulative")'); pg.keyboard.press('Escape')
        pg.focus('#task-rows button.select:has-text("Nouvelle récapitulative")'); pg.keyboard.press('Delete')
        dtxt = dialog_text()
        check('supprimer une récapitulative : choix « conserver les tâches »', 'Conserver les tâches' in dtxt and 'Supprimer aussi ses 2 tâches' in dtxt, dtxt)
        close_dialog('Conserver les tâches')
        check('tâches conservées au premier niveau', pg.locator('#task-rows tr[data-id="C"]').count() == 1 and pg.locator('#task-rows tr.summary').count() == 0)
        pg.focus('#task-rows button.select:has-text("Alpha")'); pg.keyboard.press('ArrowDown')
        check('↓ déplace la sélection dans la liste', pg.evaluate("document.activeElement.dataset.arg") == 'B' and pg.locator('#task-rows tr.selected[data-id="B"]').count() == 1)
        # Tri : D devient prédécesseur de A ; Trier doit placer D avant A.
        pg.keyboard.press('Enter'); pg.wait_for_selector('#editor:not([hidden])')
        pg.click('#task-rows button.select:has-text("Alpha")')
        pg.select_option('#dep-pick', 'D'); pg.click('button:has-text("Ajouter le prédécesseur")'); pg.click('#editor button[type=submit]')
        pg.click('button[data-click="sortTasks"]'); close_dialog('Trier')
        order = pg.evaluate("[...document.querySelectorAll('#task-rows tr[data-id]')].map(r => r.dataset.id).join()")
        check('Trier : chaque prédécesseur avant ses successeurs', order.index('D') < order.index('A') < order.index('B'), order)
        # Gestes à la souris (zoom 200 %)
        for _ in range(5): pg.click('button[aria-label="Zoom avant"]')
        bar = pg.locator('.bar[data-arg="C"]').bounding_box()
        pg.mouse.move(bar['x'] + bar['width'] / 2, bar['y'] + bar['height'] / 2); pg.mouse.down()
        pg.mouse.move(bar['x'] + bar['width'] / 2 + 60, bar['y'] + bar['height'] / 2, steps=6)
        check('glisser : barre fantôme et date visée', pg.locator('.ghost').count() == 1 and 'Date imposée' in pg.inner_text('#tooltip'))
        pg.mouse.up()
        check('glisser : date imposée et message Annuler', '📌' in pg.inner_text('#task-rows tr[data-id="C"]') and pg.is_visible('#toast button'))
        pg.click('#toast button')
        check('Annuler depuis le message', '📌' not in pg.inner_text('#task-rows tr[data-id="C"]'))
        bar = pg.locator('.bar[data-arg="C"]').bounding_box()
        pg.mouse.move(bar['x'] + bar['width'] - 2, bar['y'] + 10); pg.mouse.down()
        pg.mouse.move(bar['x'] + bar['width'] + 30, bar['y'] + 10, steps=5); pg.mouse.up()
        check('tirer le bord droit allonge la tâche', '2 j' not in pg.inner_text('#task-rows tr[data-id="C"]'), pg.inner_text('#task-rows tr[data-id="C"]'))
        pg.hover('.bar[data-arg="C"]')
        src = pg.locator('.bar[data-arg="C"] .lk-e').bounding_box()
        pg.mouse.move(src['x'] + 5, src['y'] + 5); pg.mouse.down()
        pg.mouse.move(src['x'] + 40, src['y'] + 40, steps=4)
        dst = pg.locator('.bar[data-arg="B"] .lk-s').bounding_box()
        pg.mouse.move(dst['x'] + 5, dst['y'] + 5, steps=6); pg.mouse.up()
        check('tirer un lien fin → début crée « C → B »', 'C' in pg.inner_text('#task-rows tr[data-id="B"] td:nth-child(8)'), pg.inner_text('#task-rows tr[data-id="B"]'))
        pg.mouse.move(dst['x'] + 5, dst['y'] + 5); pg.mouse.down(); pg.mouse.move(src['x'] + 5, src['y'] + 5, steps=6); pg.mouse.up()
        check('lien qui créerait une boucle : refusé avec message', 'boucle' in pg.inner_text('#toast'), pg.inner_text('#toast'))
        # Commentaires et étiquettes (EF-90, EF-91)
        pg.click('#task-rows button.select:has-text("Charlie")')
        pg.fill('#f-comment', 'Valider avec le client'); pg.click('#editor button:has-text("Ajouter le commentaire")')
        check('commentaire horodaté', 'Valider avec le client' in pg.inner_text('#comments-box'))
        check('étiquettes proposées', pg.locator('#editor .suggest button:has-text("urgent")').count() == 1)
        pg.click('#editor .suggest button:has-text("urgent")')
        pg.click('#editor button[type=submit]')
        check('📝 et étiquette visibles', '📝' in pg.inner_text('#task-rows tr[data-id="C"]'))
        pg.locator('.col-resize[data-col="name"]').focus(); pg.keyboard.press('ArrowRight'); pg.keyboard.press('ArrowRight')
        check('largeur de colonne réglable au clavier', pg.get_attribute('.col-resize[data-col="name"]', 'aria-valuenow') is not None and pg.evaluate("document.getElementById('tasks-table').classList.contains('fixed')"))
        pg.click('#btn-list')
        check('replier la liste', pg.is_hidden('#list') and pg.get_attribute('#btn-list', 'aria-expanded') == 'false')
        pg.click('#btn-list')
        pg.click('button[aria-label="Zoom à 100 %"]')
        import_file('conflict.json')
        replace_project()

        # ── Lot B : charge, rapport, impression, versions ───────────────────────────────────
        pg.click('button[data-click="openDashboard"]'); pg.wait_for_selector('#dash-win')
        pg.click('#dtab-load')
        check('onglet Charge : graphique par ressource', pg.locator('#dash-win svg.loadchart').count() == 1 and 'Alice' in pg.inner_text('#dash-win'))
        check('charge : surcharge signalée par ▲', pg.locator('#dash-win .over-mark').count() >= 1)
        pg.click('#dash-win button:has-text("Afficher les valeurs")')
        check('charge : tableau des valeurs avec « surcharge »', 'surcharge' in pg.inner_text('#ld-values'))
        axe_check(pg, 'onglet Charge')
        close_dialog('Fermer')
        pg.click('button[data-click="openReport"]'); pg.wait_for_selector('#report-preview')
        rep = pg.inner_text('#report-preview')
        check('rapport : voyant écrit en toutes lettres', 'Voyant : ' in rep and ('ROUGE' in rep or 'ORANGE' in rep or 'VERT' in rep), rep[:200])
        check('rapport : blocs indicateurs, retards, alertes', 'Indicateurs' in rep and 'Tâches en retard' in rep and 'Alertes' in rep)
        pg.uncheck('#rb-curve')
        check('rapport : un bloc se retire', pg.locator('#report-preview svg.scurve').count() == 0)
        pg.fill('#rep-note', 'Point hebdomadaire'); pg.dispatch_event('#rep-note', 'change')
        check('rapport : note reprise', 'Point hebdomadaire' in pg.inner_text('#report-preview'))
        axe_check(pg, "rapport d'état")
        pg.click('#rep-win button:has-text("Copier le texte")')
        pg.wait_for_timeout(200)
        clip = read_clipboard(pg)
        check('rapport : texte brut copié', 'Voyant : ' in clip and 'Point hebdomadaire' in clip, clip[:120])
        close_dialog('Fermer')
        pg.click('button[data-click="openPrint"]')
        axe_check(pg, "fenêtre d'impression")
        pg.evaluate("window.print = () => {}")
        close_dialog('Imprimer')
        pg.wait_for_timeout(150)
        check('impression : tableau du Gantt avec en-tête répété', pg.evaluate("document.body.classList.contains('printing') && !!document.querySelector('#print-area table.print-gantt thead .pg-time')"))
        pg.wait_for_timeout(1700)
        check('impression : nettoyage après impression', pg.evaluate("!document.body.classList.contains('printing')"))
        pg.click('button[data-click="openVersions"]')
        pg.fill('#ver-name', 'Avant revue'); pg.click('#ver-win button:has-text("Enregistrer l\'état actuel")')
        check('version enregistrée', 'Avant revue' in pg.inner_text('#ver-win'))
        axe_check(pg, 'fenêtre Versions')
        close_dialog('Fermer')
        pg.fill('#project-start', '2026-02-02'); pg.dispatch_event('#project-start', 'change')
        pg.click('button[data-click="openVersions"]')
        pg.click('#ver-win button:has-text("Restaurer Avant revue")'); close_dialog('Restaurer')
        check('version restaurée', pg.input_value('#project-start') == '2026-01-05')
        close_dialog('Fermer')
        pg.click('#btn-undo')
        check('restauration annulée par « Annuler »', pg.input_value('#project-start') == '2026-02-02')
        import_file('conflict.json')
        replace_project()

        # ── Ressources ───────────────────────────────────────────────────────────────────────
        pg.click('button:has-text("Ressources")')
        pg.wait_for_selector('#res-win')
        axe_check(pg, 'fenêtre Ressources')
        pg.click('#res-win button:has-text("Ajouter la ressource")')
        names = pg.eval_on_selector_all('#res-win tbody input[type=text][aria-label^="Nom"]', 'els => els.map(e => e.value)')
        check('ressource ajoutée', len(names) == 2, names)
        last = pg.locator('#res-win tbody tr:last-child input[type=text]').first
        last.fill('alice'); last.press('Tab')
        check('nom en double refusé (casse ignorée)', 'déjà pris' in pg.inner_text('#res-win'), pg.inner_text('#res-win'))
        check('RGAA 11.10 : les erreurs de la fenêtre Ressources sont annoncées (role="alert"), comme les autres fenêtres',
              pg.eval_on_selector_all('#res-win p.field-error[id^="rerr-"]', 'els => els.length === 2 && els.every(e => e.getAttribute("role") === "alert")'))
        pg.keyboard.press('Escape')
        check('Échap ferme la fenêtre', pg.query_selector('dialog[open]') is None)
        pg.click('button:has-text("Ressources")')
        pg.wait_for_selector('#res-win')
        pg.click('dialog[open] button.dlg-x')
        check('croix : une fenêtre à effet immédiat se ferme sans question', pg.query_selector('dialog[open]') is None)
        pg.click('button[data-click="openCalendar"]')
        pg.wait_for_selector('#cal-win')
        pg.click('dialog[open] button.dlg-x')
        check('croix : calendrier non modifié, fermeture sans question', pg.query_selector('dialog[open]') is None)

        # ── Export puis réimport ─────────────────────────────────────────────────────────────
        open_disc(pg, '#btn-file'); pg.click('button:has-text("Exporter")')
        with pg.expect_download() as dl:
            close_dialog('Exporter')
        path = dl.value.path()
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        check('export : nom de fichier', dl.value.suggested_filename == 'projet_de_test_gantt.json', dl.value.suggested_filename)
        check('export : format 4 avec la version (« app »), tâches et ressources', data['format'] == 4 and data['app'] == VERSION and [t['id'] for t in data['tasks']] == ['A', 'B'] and data['tasks'][1]['res'] == 'Alice')
        files['export.json'] = path
        import_file('export.json')
        check('réimport accepté', 'Aperçu' in dialog_text())
        replace_project()

        # ── Lot C : exports multiformats, chiffrement, assistant d'import, copier-coller ─────
        import zipfile
        open_disc(pg, '#btn-file'); pg.click('button:has-text("Exporter")')
        pg.wait_for_selector('#exp-win')
        axe_check(pg, "fenêtre d'export")
        pg.check('#exp-f-xlsx')
        with pg.expect_download() as dl:
            close_dialog('Exporter')
        xp = dl.value.path()
        with zipfile.ZipFile(xp) as z:
            names = z.namelist(); sheet1 = z.read('xl/worksheets/sheet1.xml').decode()
        check('export Excel : classeur valide', dl.value.suggested_filename.endswith('.xlsx') and 'xl/workbook.xml' in names and 'Conception' in sheet1, names)
        open_disc(pg, '#btn-file'); pg.click('button:has-text("Exporter")'); pg.check('#exp-f-csv')
        with pg.expect_download() as dl:
            close_dialog('Exporter')
        csvt = Path(dl.value.path()).read_bytes()
        check('export CSV : BOM et point-virgule', csvt.startswith(b'\xef\xbb\xbf') and b';' in csvt and 'Revue' in csvt.decode('utf-8-sig'))
        open_disc(pg, '#btn-file'); pg.click('button:has-text("Exporter")'); pg.check('#exp-f-msp')
        with pg.expect_download() as dl:
            close_dialog('Exporter')
        mspx = Path(dl.value.path()).read_text(encoding='utf-8')
        check('export MS Project : XML avec tâches et lien', '<Project' in mspx and '<Name>Revue</Name>' in mspx, mspx[:300])
        files['export.xml'] = dl.value.path()
        open_disc(pg, '#btn-file'); pg.click('button:has-text("Exporter")'); pg.check('#exp-f-png')
        with pg.expect_download() as dl:
            close_dialog('Exporter')
        png = Path(dl.value.path()).read_bytes()
        check('export PNG : image', png[:8] == b'\x89PNG\r\n\x1a\n' and len(png) > 2000, len(png))
        import_file('export.xml')
        check('import MS Project : aperçu', 'Aperçu' in dialog_text() and '2 tâches' in dialog_text(), dialog_text())
        replace_project()
        check('import MS Project : tâches relues', 'Revue' in pg.inner_text('#task-rows') and 'Conception' in pg.inner_text('#task-rows'))
        # Chiffrement : mot de passe court refusé, aller-retour réussi, mauvais mot de passe refusé
        open_disc(pg, '#btn-file'); pg.click('button:has-text("Exporter")'); pg.check('#exp-f-json'); pg.check('#exp-protect')
        pg.fill('#exp-pwd', 'court'); pg.fill('#exp-pwd2', 'court')
        close_dialog('Exporter')
        check('mot de passe trop court refusé', '12' in pg.inner_text('#exp-err'), pg.inner_text('#exp-err'))
        pg.fill('#exp-pwd', 'une phrase de passe solide'); pg.fill('#exp-pwd2', 'une phrase de passe solide')
        with pg.expect_download(timeout=60000) as dl:
            close_dialog('Exporter')
        env = json.loads(Path(dl.value.path()).read_text(encoding='utf-8'))
        check('export chiffré : enveloppe AES-GCM sans texte clair', env.get('encrypted') is True and env['cipher']['name'] == 'AES-256-GCM' and 'Revue' not in json.dumps(env))
        files['enc.json'] = dl.value.path()
        import_file('enc.json')
        pg.wait_for_selector('#ask-pwd'); pg.fill('#ask-pwd', 'mauvais mot de passe'); close_dialog('Valider')
        pg.wait_for_timeout(1500)
        check('mauvais mot de passe : refus générique', 'mot de passe' in dialog_text().lower(), dialog_text())
        while pg.query_selector('dialog[open]'): pg.keyboard.press('Escape')
        import_file('enc.json')
        pg.wait_for_selector('#ask-pwd'); pg.fill('#ask-pwd', 'une phrase de passe solide'); close_dialog('Valider')
        pg.wait_for_selector('dialog[open] :text("Aperçu")', timeout=30000)
        check('fichier chiffré rouvert avec le bon mot de passe', '2 tâches' in dialog_text())
        replace_project()
        # Assistant d'import CSV
        import_file('sheet.csv')
        pg.wait_for_selector('#wiz')
        check('assistant : étape 1, en-têtes détectés', 'Étape 1 sur 3' in dialog_text() and pg.is_checked('#wiz-header'))
        axe_check(pg, "assistant d'import")
        close_dialog('Suivant')
        check('assistant : correspondance proposée', pg.eval_on_selector('#wiz-map-name', 'e => e.selectedOptions[0].text').endswith('Nom') and pg.eval_on_selector('#wiz-map-id', 'e => e.value') == '')
        close_dialog('Suivant')
        wt = dialog_text()
        check('assistant : lignes en erreur listées', '2 ligne(s) valide(s) sur 4' in wt and 'la tâche 9 est introuvable' in wt, wt)
        pg.check('#wiz-m-add')
        close_dialog('Importer')
        rows = pg.inner_text('#task-rows')
        check('assistant : tâches valides ajoutées, liens par N°', 'Cadrage' in rows and 'Maquette' in rows and 'Recette' not in rows, rows)
        pg.click('#btn-undo')
        check("assistant : l'import s'annule", 'Cadrage' not in pg.inner_text('#task-rows'))
        # Copier-coller
        pg.click('#task-rows tr[data-id="B"] button.select')
        n0 = pg.locator('#task-rows tr').count()
        pg.evaluate("document.activeElement && document.activeElement.blur()")

        def copy_tsv():
            # Chromium : événement « copy » simulé avec son DataTransfer. Firefox ignore le clipboardData passé au
            # constructeur d'un ClipboardEvent : on y passe par un vrai Ctrl + C puis on relit le presse-papiers.
            if BROWSER == 'firefox':
                pg.keyboard.press('Control+c')
                return read_clipboard(pg)
            return pg.evaluate("""() => { const dt = new DataTransfer(); document.dispatchEvent(new ClipboardEvent('copy', {clipboardData: dt, bubbles: true})); return dt.getData('text/plain'); }""")

        def paste_tsv(text):
            # Même raison que copy_tsv() : sous Firefox, le texte est écrit dans le presse-papiers puis collé par Ctrl + V.
            if BROWSER == 'firefox':
                pg.evaluate("(t) => navigator.clipboard.writeText(t)", text)
                pg.keyboard.press('Control+v')
                return
            pg.evaluate("""(t) => { const dt = new DataTransfer(); dt.setData('text/plain', t); document.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true})); }""", text)

        tsv = copy_tsv()
        check('copier : texte tabulé', '\t' in tsv and 'Revue' in tsv, tsv)
        paste_tsv(tsv)
        check('coller : copie ajoutée', pg.locator('#task-rows tr').count() == n0 + 1 and pg.inner_text('#task-rows').count('Revue') == 2, pg.inner_text('#task-rows'))
        paste_tsv('Essai collé\t2')
        check('coller depuis un tableur', 'Essai collé' in pg.inner_text('#task-rows'), pg.inner_text('#task-rows'))
        check("grand écran : le panneau d'édition ne recouvre pas la barre d'outils",
              pg.evaluate("document.getElementById('btn-undo').getBoundingClientRect().right <= document.getElementById('editor').getBoundingClientRect().left"))
        pg.click('#btn-undo'); pg.click('#btn-undo')
        check('collages annulés', pg.locator('#task-rows tr').count() == n0)
        pg.click('button[data-arg="task"]'); pg.click('#btn-undo')
        check("annuler la création ferme la fiche de la tâche disparue", pg.is_hidden('#editor'))
        import_file('conflict.json')
        replace_project()

        # ── Langue ───────────────────────────────────────────────────────────────────────────
        pg.click('#btn-lang')
        check('langue anglaise : libellés', pg.inner_text('button[data-arg="task"]') == '+ Task' and pg.get_attribute('html', 'lang') == 'en')
        check('langue anglaise : dates', 'Mon 05 Jan 2026' in pg.inner_text('#kpis'), pg.inner_text('#kpis'))
        pg.click('#btn-lang')

        # ── Fermeture avec modifications (EF-53) ────────────────────────────────────────────
        pg.click('button:has-text("+ Zoom")') if pg.query_selector('button:has-text("+ Zoom")') else pg.click('button[aria-label="Zoom avant"]')
        check('zoomer ne marque pas le projet comme modifié', pg.evaluate("(() => { const e = new Event('beforeunload', {cancelable: true}); window.dispatchEvent(e); return e.defaultPrevented; })()") is False)
        pg.fill('#project-start', '2026-01-12'); pg.dispatch_event('#project-start', 'change')
        check('une modification déclenche l\'avertissement', pg.evaluate("(() => { const e = new Event('beforeunload', {cancelable: true}); window.dispatchEvent(e); return e.defaultPrevented; })()") is True)

        # ── Thème sombre : contraste ─────────────────────────────────────────────────────────
        pg.click('#btn-theme')  # clair (défaut) → sombre
        check('thème sombre appliqué', pg.get_attribute('html', 'data-theme') == 'dark')
        axe_check(pg, 'vue principale en thème sombre')

        # ── Changer de langue ne déplace pas les boutons (EF-158) ────────────────────────────
        # À largeur égale, chaque contrôle des barres garde sa position (x, y, donc sa ligne) en français et en anglais.
        BARS = """() => [...document.querySelectorAll('header.topbar :is(button, select, input, .g-label, h1, #project-label), #viewbar :is(button, select, input, .g-label, #view-count)')]
          .filter(e => e.getClientRects().length).map(e => { const r = e.getBoundingClientRect();
            return [e.id || e.dataset.click + ':' + (e.dataset.arg || '') || e.textContent.trim(), Math.round(r.x), Math.round(r.y)]; })"""
        for width in (1920, 1280, 1024):
            pg.set_viewport_size({'width': width, 'height': 900}); pg.wait_for_timeout(150)
            fr = pg.evaluate(BARS)
            pg.click('#btn-lang'); pg.wait_for_timeout(150)
            en = pg.evaluate(BARS)
            pg.click('#btn-lang'); pg.wait_for_timeout(150)
            moved = [(a[0], a[1:], b[1:]) for a, b in zip(fr, en) if abs(a[1] - b[1]) > 1 or abs(a[2] - b[2]) > 1]
            check(f'EF-158 : à {width} px, changer de langue ne déplace aucun contrôle des barres ({len(fr)} contrôles)',
                  len(fr) == len(en) and not moved, moved[:6])
        hid = pg.evaluate("[...document.querySelectorAll('#btn-resolve, #btn-home')].map(b => [b.id, b.hidden, b.style.getPropertyValue('min-inline-size')])")
        check('EF-158 : un bouton masqué au moment de la mesure a aussi sa largeur réservée', all(h[2].endswith('em') for h in hid), hid)
        pg.set_viewport_size({'width': 1280, 'height': 900})

        # ── Fenêtre ouverte : la page derrière ne défile pas (EF-159, tablette EX-16) ─────────
        # Petit écran tactile (flux ordinaire, la page défile) : la molette ou le doigt sur une fenêtre fait défiler son
        # contenu, jamais la page derrière, y compris une fois le contenu au bout. Toutes les fenêtres de la barre.
        tctx = new_context(browser, viewport={'width': 690, 'height': 378}, has_touch=True, locale='fr-FR')
        tp = tctx.new_page(); tp.goto(HTML.as_uri()); tp.wait_for_timeout(300)
        tp.set_input_files('#file-input', str(Path(__file__).resolve().parent / 'fixtures' / 'legende-nombreuses-ressources.json'))
        tp.wait_for_selector('dialog[open]'); tp.locator('dialog[open] button', has_text='Remplacer').first.click(); tp.wait_for_timeout(200)
        cdp = tctx.new_cdp_session(tp) if BROWSER == 'chromium' else None
        leaks = []
        for act in ('openSettings', 'openResources', 'openCategories', 'openTags', 'openCalendar', 'openBaselines', 'openDashboard',
                    'openReport', 'openPrint', 'openHelp', 'openLibrary', 'openColumns', 'openVersions'):
            tp.evaluate("window.scrollTo(0, 40)")
            tp.evaluate(f"document.querySelector('[data-click={act}]').click()")
            try: tp.wait_for_selector('dialog[open]', timeout=3000)
            except Exception: leaks.append((act, 'pas de fenêtre')); continue
            tp.wait_for_timeout(100)
            y0 = tp.evaluate('scrollY')
            for part in ('.dialog-body', '.dialog-head'):
                bx = tp.locator(f'dialog[open] {part}').first.bounding_box()
                if not bx: continue
                x, y = bx['x'] + bx['width'] / 2, bx['y'] + min(bx['height'] / 2, 40)
                tp.mouse.move(x, y)
                for _ in range(12): tp.mouse.wheel(0, 300); tp.wait_for_timeout(20)
                if cdp:  # vrai glissé du doigt (Chromium seulement : Firefox piloté n'a pas d'événements tactiles)
                    for _ in range(3):
                        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y + 60}]})
                        for i in range(1, 9):
                            cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y + 60 - i * 15}]}); tp.wait_for_timeout(16)
                        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); tp.wait_for_timeout(120)
            tp.wait_for_timeout(200)
            y1 = tp.evaluate('scrollY')
            if y1 != y0: leaks.append((act, y0, y1))
            tp.keyboard.press('Escape'); tp.wait_for_timeout(100)
            if tp.query_selector('dialog[open]'): leaks.append((act, 'Échap ne ferme pas')); tp.keyboard.press('Escape')
        check('EF-159 : fenêtre ouverte, la molette et le doigt ne font pas défiler la page derrière (13 fenêtres)', not leaks, leaks)
        tp.evaluate("document.querySelector('[data-click=openSettings]').click()"); tp.wait_for_selector('dialog[open]')
        body = tp.locator('dialog[open] .dialog-body').bounding_box(); tp.mouse.move(body['x'] + 20, body['y'] + 20); tp.mouse.wheel(0, 200); tp.wait_for_timeout(200)
        check('EF-159 : le contenu de la fenêtre défile lui-même', tp.evaluate("document.querySelector('dialog[open] .dialog-body').scrollTop") > 0)
        tp.keyboard.press('Escape'); tp.wait_for_timeout(100)
        lay = tp.evaluate("['list', 'gantt'].map(id => Math.round(document.getElementById(id).getBoundingClientRect().width))")
        check('EF-161 : écran tactile étroit, la liste et le Gantt prennent chacun toute la largeur (une colonne)', min(lay) >= 680, lay)
        # Écran étroit (EF-161) : la liste et le Gantt ne défilent pas verticalement par eux-mêmes ; posé sur eux, le doigt
        # ou la molette fait défiler la page (aucun blocage du défilement vertical).
        # Molette d'abord sur les deux zones, puis le doigt : l'élan d'un glissé (inertie) perturberait la molette suivante.
        # Vers le haut : la zone peut être en bas de la page, où il ne reste rien à faire défiler vers le bas.
        stuck = []
        def _at_end(sel):
            tp.evaluate(f"document.querySelector('{sel}').scrollIntoView({{block: 'end'}})"); tp.wait_for_timeout(150)
            bx = tp.locator(sel).bounding_box()
            return tp.evaluate('scrollY'), bx['x'] + min(bx['width'] / 2, 200), 120
        for sel in ('#list', '#gantt'):
            y0, x, y = _at_end(sel); tp.mouse.move(x, y)
            for _ in range(4): tp.mouse.wheel(0, -200); tp.wait_for_timeout(60)
            tp.wait_for_timeout(500); y1 = tp.evaluate('scrollY')
            if not y1 < y0 - 50: stuck.append(('molette', sel, y0, y1))
        if cdp:  # vrai glissé du doigt (Chromium seulement)
            for sel in ('#list', '#gantt'):
                y0, x, y = _at_end(sel)
                cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
                for i in range(1, 9):
                    cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y + i * 10}]}); tp.wait_for_timeout(16)
                cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); tp.wait_for_timeout(1000)
                y1 = tp.evaluate('scrollY')
                if not y1 < y0 - 30: stuck.append(('doigt', sel, y0, y1))
        check('EF-161 : écran étroit, la molette et le doigt sur la liste ou le Gantt font défiler la page', not stuck, stuck)
        tctx.close()
        # ── Corps de fenêtre qui déborde : atteignable au clavier (EF-160, RGAA 12.13) ─────────
        # 320 px de large : zoom 400 % d'un écran de 1280 px. 400 px de haut : au-dessus du seuil (20em) où toute la
        # fenêtre défile ; c'est alors le corps seul qui défile. Un message n'a aucun contrôle dans son corps : sans arrêt
        # de tabulation, le texte caché ne se lit pas au clavier (Chromium avant 130, Safari).
        pg.set_viewport_size({'width': 320, 'height': 400})
        import_file('cycle-long.json')
        pg.wait_for_timeout(100)
        body_attrs = pg.evaluate("""() => { const d = [...document.querySelectorAll('dialog[open]')].pop(), b = d.querySelector('.dialog-body');
            return { over: b.scrollHeight > b.clientHeight + 1, tab: b.getAttribute('tabindex'), role: b.getAttribute('role'),
                     named: b.getAttribute('aria-labelledby') === d.querySelector('h2').id }; }""")
        check('fenêtre longue à 400 % : le corps déborde', body_attrs['over'], body_attrs)
        check('fenêtre longue à 400 % : le corps est un arrêt de tabulation nommé (tabindex 0, région, titre)',
              body_attrs['tab'] == '0' and body_attrs['role'] == 'region' and body_attrs['named'], body_attrs)
        axe_check(pg, 'message long à 400 %')
        pg.keyboard.press('Shift+Tab')
        check('fenêtre longue : Maj+Tab depuis « Valider » atteint le corps',
              pg.evaluate("document.activeElement.classList.contains('dialog-body')"))
        pg.keyboard.press('End')
        pg.wait_for_timeout(400)  # défilement éventuellement animé
        check('fenêtre longue : Fin fait défiler le corps au clavier',
              pg.evaluate("document.activeElement.scrollTop > 0"))
        check('fenêtre longue : le corps ne contient aucun contrôle (message seul)',
              pg.evaluate("![...document.querySelectorAll('dialog[open]')].pop().querySelector('.dialog-body button, .dialog-body input, .dialog-body a')"))
        # Écran agrandi : le corps ne déborde plus et n'est plus un arrêt de tabulation, sauf tant qu'il a le focus.
        pg.set_viewport_size({'width': 1500, 'height': 950})
        pg.wait_for_timeout(150)
        check('corps agrandi mais focalisé : arrêt de tabulation gardé',
              pg.evaluate("document.activeElement.getAttribute('tabindex') === '0'"))
        pg.keyboard.press('Tab')
        pg.wait_for_timeout(150)
        check('corps qui ne déborde plus : attributs retirés quand le focus le quitte',
              pg.evaluate("""(() => { const b = [...document.querySelectorAll('dialog[open]')].pop().querySelector('.dialog-body');
                  return !b.hasAttribute('tabindex') && !b.hasAttribute('role') && !b.hasAttribute('aria-labelledby'); })()"""))
        pg.keyboard.press('Escape')
        pg.wait_for_selector('dialog[open]', state='detached')
        # Écran très bas (zoom 400 % d'un écran de 1280 × 1024) : c'est toute la fenêtre qui défile, boutons compris.
        pg.set_viewport_size({'width': 320, 'height': 256})
        import_file('cycle-long.json')
        pg.wait_for_timeout(100)
        axe_check(pg, 'message long à 400 % sur un écran bas')
        pg.keyboard.press('Escape')
        pg.wait_for_selector('dialog[open]', state='detached')
        pg.set_viewport_size({'width': 1500, 'height': 950})

        check('aucune erreur JavaScript pendant le parcours', not errors and not csp, (errors, csp))
        browser.close()

    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} vérifications réussies.")
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
