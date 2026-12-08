#!/usr/bin/env python3
"""Tests de bout en bout du budget, étape A (EF-112 à EF-127, RG-35 à RG-43, recette R-71 à R-84).

    python3 tools/build.py && python3 tests/test_v3_budget.py

Toutes les données sont fictives (EX-12).
"""
import re
import json
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_v3 import HTML, axe_check, check, is_csp_message, is_webkit_select_css, launch, open_disc, results  # noqa: E402


def sp(s):
    """Espaces insécables et fines normalisés, pour comparer les textes affichés."""
    return (s or '').replace(' ', ' ').replace(' ', ' ')


def budget_project(**over):
    """Données de R-74 : T1 terminée, T2 à 40 %, provision 40,00, aujourd'hui = 14/01/2026."""
    p = {
        'format': 3, 'name': 'Projet budget', 'projectStart': '2026-01-05', 'provision': 4000,
        'tasks': [
            {'id': 'T1', 'name': 'Etude', 'dur': 5, 'pct': 100, 'realEnd': '2026-01-09', 'cat': 'Etudes', 'budget': 10000, 'actual': 9000},
            {'id': 'T2', 'name': 'Realisation', 'dur': 5, 'deps': ['T1'], 'pct': 40, 'cat': 'Etudes', 'budget': 30000, 'actual': 10000},
            {'id': 'J', 'name': 'Jalon', 'type': 'milestone', 'dur': 0, 'deps': ['T2']},
        ],
        'resources': [{'name': 'Alice'}], 'categories': [{'name': 'Etudes', 'color': '#4d9fff'}],
    }
    p.update(over)
    return p


def main():
    tmp = Path(tempfile.mkdtemp())
    files = {}

    def write(name, obj):
        f = tmp / name
        f.write_text(obj if isinstance(obj, str) else json.dumps(obj), encoding='utf-8')
        files[name] = str(f)

    write('budget.json', budget_project())
    write('neg.json', budget_project(tasks=[{'id': 'A', 'name': 'x', 'dur': 2, 'budget': -5}]))
    write('milestone.json', budget_project(tasks=[{'id': 'M', 'name': 'j', 'type': 'milestone', 'dur': 0, 'budget': 100}]))
    write('sheet.csv', 'Nom;Durée;Budget;Coût réel\nUn;3;1 234,56;10\nDeux;2;abc;\nTrois;4;250,5;99,999\n')

    with sync_playwright() as p:
        browser = launch(p)  # navigateur choisi par BROWSER (chromium par défaut, firefox, webkit)
        ctx = browser.new_context(viewport={'width': 1500, 'height': 950}, locale='fr-FR', accept_downloads=True)
        pg = ctx.new_page()
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('console', lambda m: errors.append(m.text) if (m.type == 'error' or is_csp_message(m.text)) and not is_webkit_select_css(m.text) else None)
        pg.clock.set_fixed_time('2026-01-14T10:00:00')
        pg.goto(HTML.as_uri())
        pg.wait_for_selector('#task-rows tr')

        def masked_field(sel, label):
            """EF-125 (3 novembre 2026) : un montant masqué est un texte « •••• » lu « montant masqué », relié à son étiquette,
            hors de l'ordre de tabulation comme l'ancien champ désactivé ; plus aucun champ ne contient « •••• »."""
            return pg.evaluate("""([sel, label]) => {
                const el = document.querySelector(sel);
                if (!el || el.tagName !== 'OUTPUT' || el.tabIndex >= 0) return 'pas un texte hors tabulation : ' + (el && el.outerHTML);
                const lab = [...el.labels].map(l => l.textContent.trim());
                if (!lab.includes(label)) return 'étiquette ' + JSON.stringify(lab);
                const dots = el.querySelector('[aria-hidden="true"]'), sr = el.querySelector('.sr-only');
                if (!dots || dots.textContent !== '••••' || !sr || sr.textContent !== 'montant masqué') return 'rendu ' + el.innerHTML;
                if ([...document.querySelectorAll('input')].some(i => i.value === '••••')) return 'un champ contient encore ••••';
                return 'ok'; }""", [sel, label])

        def btn(label, scope='dialog[open]'):
            pg.locator(scope).last.locator(f'button:has-text("{label}")').first.click()
            pg.wait_for_timeout(80)

        def load(name):
            pg.set_input_files('#file-input', files[name])
            pg.wait_for_selector('dialog[open]')
            # EF-52 : remplacer un projet modifié demande une confirmation de plus.
            for _ in range(2):
                b = pg.locator('dialog[open]').last.locator('button:has-text("Remplacer le projet ouvert")')
                if b.count():
                    b.first.click()
                    pg.wait_for_timeout(120)
            pg.wait_for_timeout(150)

        def cell(id_):
            # Texte visible seulement : le texte réservé aux lecteurs d'écran (.sr-only) est exclu.
            return sp(pg.evaluate("""id => {
              const tds = [...document.querySelectorAll('#task-rows tr[data-id="' + id + '"] td.money')];
              const v = tds.map(c => { const td = c.cloneNode(true); td.querySelectorAll('.sr-only').forEach(n => n.remove()); return td.textContent.trim(); }); return v.every(x => !x) ? '' : v.join(' / ');
            }""", id_))

        def open_task(id_):
            pg.click(f'#task-rows tr[data-id="{id_}"] button.select')
            pg.wait_for_selector('#editor:not([hidden])')

        def esc():
            pg.keyboard.press('Escape')
            pg.wait_for_timeout(80)

        # Notes de recette : thème clair par défaut, raccourcis au survol (désactivables).
        check('thème clair par défaut', pg.get_attribute('html', 'data-theme') == 'light')
        tip = lambda sel: pg.get_attribute(sel, 'title')
        check('raccourci au survol : Annuler (Ctrl + Z)', tip('#btn-undo') == 'Annuler (Ctrl + Z)', tip('#btn-undo'))
        check('raccourci au survol : zoom avant (+)', '(+)' in (tip('#viewbar button[data-click="zoom"][data-arg="1"]') or ''))
        pg.click('#btn-settings'); pg.uncheck('#set-tips'); pg.wait_for_timeout(100)
        check('raccourcis masqués : plus d\'infobulle', tip('#btn-undo') is None, tip('#btn-undo'))
        pg.check('#set-tips'); pg.wait_for_timeout(100)
        check('raccourcis réaffichés', tip('#btn-undo') == 'Annuler (Ctrl + Z)')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
        # ── Projet vide : pas d'onglet Budget (EF-117) ────────────────────────────────────────
        heads = pg.evaluate("[...document.querySelectorAll('#tasks-table thead th')].map(t => t.textContent.trim())")
        check('RG-52 : un projet sans montant n\'affiche ni Budget ni Coût réel dans la liste', 'Budget' not in heads and 'Coût réel' not in heads, heads)
        check('sans montant, aucune cellule de montant dans les lignes', pg.evaluate("[...document.querySelectorAll('#task-rows tr[data-id]')].every(tr => tr.querySelectorAll('td.money').length === 0)"))
        pg.click('button[data-click="openDashboard"]')
        check('sans montant, pas d\'onglet Budget', pg.locator('#dash-win [role="tab"]').count() == 2)
        esc()

        # ── R-74 : colonne, fiche, onglet ────────────────────────────────────────────────────
        load('budget.json')
        heads = pg.evaluate("[...document.querySelectorAll('#tasks-table thead th')].map(t => t.textContent.trim())")
        check('RG-52 : dès le premier montant, deux colonnes distinctes « Budget » et « Coût réel » en fin de liste', heads[-2:] == ['Budget', 'Coût réel'] and 'Budget / Réel' not in ' '.join(heads), heads)
        check('chaque ligne a une cellule Budget et une cellule Coût réel', pg.evaluate("[...document.querySelectorAll('#task-rows tr[data-id]')].every(tr => tr.querySelectorAll('td.money').length === 2)"))
        check('colonne : budget puis coût réel de T1', '100,00 € / 90,00 €' in cell('T1'), cell('T1'))
        check('colonne : un jalon n\'a aucun montant', cell('J') == '')

        open_task('T1')
        check('fiche : budget et coût réel en unités', pg.input_value('#f-budget') == '100' and pg.input_value('#f-actual') == '90')
        check('fiche : le coût réel explique ce qu\'il compte', 'factures engagées' in pg.inner_text('#editor'))
        axe_check(pg, 'fiche de tâche avec le groupe Budget')

        # R-71 : saisies refusées avec la limite, acceptées en centimes
        for raw, msg in [('12,345', 'deux décimales'), ('-5', 'négatif'), ('50 000 000 000,01', '50 000 000 000,00'), ('abc', 'écrire un montant')]:
            pg.fill('#f-budget', raw)
            pg.click('#edit-form button[type=submit]')
            err = sp(pg.inner_text('#f-budget-err'))
            check(f'R-71 : « {raw} » refusé avec un message ({msg})', msg in err and pg.is_visible('#editor') and pg.get_attribute('#f-budget', 'aria-invalid') == 'true', err)
        pg.fill('#f-budget', '1 234,56')
        pg.fill('#f-actual', '1234.5')
        pg.click('#edit-form button[type=submit]')
        check('R-71 : « 1 234,56 » et « 1234.5 » enregistrés', '1 234,56 € / 1 234,50 €' in cell('T1'), cell('T1'))
        pg.click('#btn-undo')
        check('annuler rétablit les montants', '100,00 € / 90,00 €' in cell('T1'), cell('T1'))

        open_task('J')
        check('fiche d\'un jalon : aucun champ de montant', pg.locator('#f-budget').count() == 0)
        esc()

        # ── Onglet Budget (EF-117, EF-118, R-72, R-74) ────────────────────────────────────────
        pg.click('button[data-click="openDashboard"]')
        check('avec des montants, l\'onglet Budget apparaît', pg.locator('#dtab-budget').count() == 1)
        pg.click('#dtab-budget')
        tiles = sp(pg.inner_text('#bud-tiles'))
        for needle in ['400,00 €', '40,00 €', '440,00 €', '190,00 €', '250,00 €']:
            check(f'onglet Budget : indicateur {needle}', needle in tiles, tiles)
        cats = sp(pg.inner_text('#bud-cats'))
        check('tableau par catégorie : Etudes 400,00 € / 190,00 € / 210,00 €', 'Etudes' in cats and '400,00 €' in cats and '210,00 €' in cats, cats)
        check('courbe des coûts présente, avec un titre', pg.locator('#dpanel svg.scurve').count() == 1)
        pg.click('button[data-click="dashCostValues"]')
        vals = sp(pg.inner_text('#bud-values'))
        check('R-74 : tableau des valeurs, semaine 1 prévu 100,00 réel 90,00', '100,00 €' in vals and '90,00 €' in vals and '400,00 €' in vals, vals)
        axe_check(pg, 'onglet Budget du tableau de bord')
        pg.click('#sc-month')
        check('R-74 : par mois, une seule période', pg.locator('#bud-values tbody tr').count() == 1)
        esc()

        # ── Fenêtre du projet : devise et provision (EF-114) ──────────────────────────────────
        pg.click('#project-label')
        check('fenêtre du projet : devise et provision', pg.input_value('#p-currency') == '€' and pg.input_value('#p-provision') == '40')
        axe_check(pg, 'fenêtre du projet avec devise et provision')
        pg.fill('#p-currency', '')
        btn('Enregistrer')
        check('devise vide refusée', pg.is_visible('#p-currency-err'))
        pg.fill('#p-currency', 'CHF'); pg.fill('#p-provision', '12,5')
        btn('Enregistrer')
        check('devise CHF : affichée après le montant', 'CHF' in cell('T1'), cell('T1'))
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget')
        check('provision 12,50 dans l\'onglet Budget', '12,50 CHF' in sp(pg.inner_text('#bud-tiles')), sp(pg.inner_text('#bud-tiles')))
        esc()
        pg.click('#project-label'); pg.fill('#p-currency', '€'); pg.fill('#p-provision', '40'); btn('Enregistrer')

        # ── R-83 : affichage compact ─────────────────────────────────────────────────────────
        open_task('T2'); pg.fill('#f-budget', '1234567,89'); pg.click('#edit-form button[type=submit]')
        check('R-83 : 1 234 567,89 s\'affiche « 1,23 M € » dans la colonne', '1,23 M €' in cell('T2'), cell('T2'))
        check('R-84 : le lecteur d\'écran lit le montant complet', '1 234 567,89 €' in sp(pg.evaluate("document.querySelector('#task-rows tr[data-id=\"T2\"] td.money .sr-only').textContent")))
        open_task('T2')
        check('R-84 : la fiche affiche le montant complet', pg.input_value('#f-budget') == '1234567,89')
        esc()
        pg.click('#btn-undo')

        # ── R-78 : masquage ──────────────────────────────────────────────────────────────────
        look = "(() => { const c = getComputedStyle(document.getElementById('btn-mask')); return [c.backgroundColor, c.boxShadow]; })()"
        look_off = pg.evaluate(look)
        pg.click('#btn-mask'); pg.mouse.move(0, 0)
        check('masquage : bouton à bascule enfoncé', pg.get_attribute('#btn-mask', 'aria-pressed') == 'true')
        # Recette du 7 décembre 2026 (fiche Montants masqués, étape 1) : l'état enfoncé doit aussi se voir.
        look_on = pg.evaluate(look)
        check('masquage : le bouton enfoncé se voit (fond et ombre intérieure)', look_on[0] != look_off[0] and 'inset' in look_on[1], f'{look_off} → {look_on}')
        check('masquage : « •••• » dans la colonne, sans montant', '••••' in cell('T1') and '100' not in cell('T1'), cell('T1'))
        check('masquage : nom accessible « montant masqué »', 'montant masqué' in pg.evaluate("document.querySelector('#task-rows tr[data-id=\"T1\"] td.money').textContent"))
        open_task('T1')
        for sel, label in [('#f-budget', 'Budget (€)'), ('#f-actual', 'Coût réel cumulé (€)')]:
            r = masked_field(sel, label)
            check(f'EF-125 : {label} masqué, texte « •••• » lu « montant masqué » avec son étiquette, hors tabulation', r == 'ok', r)
        check('EF-125 : la fiche reste enregistrable, les montants masqués ne sont pas modifiés',
              pg.evaluate("document.querySelector('#f-budget').name") == 'budget')
        axe_check(pg, 'fiche de tâche, montants masqués')
        pg.fill('#f-name', 'T1 renommée'); pg.click('#edit-form button[type=submit]'); pg.wait_for_timeout(120)
        pg.click('#btn-mask'); pg.wait_for_timeout(80)
        check('EF-125 : enregistrer la fiche pendant le masquage garde le budget et le coût réel',
              '100,00 € / 90,00 €' in cell('T1') and 'T1 renommée' in sp(pg.inner_text('#task-rows tr[data-id="T1"]')), cell('T1'))
        pg.click('#btn-mask'); pg.wait_for_timeout(80)
        pg.click('#project-label'); pg.wait_for_selector('#p-provision')
        for sel, label in [('#p-provision', 'Provision globale (€)'), ('#p-etc', 'Reste à faire estimé, ETC (€)')]:
            r = masked_field(sel, label)
            check(f'EF-125 : fenêtre du projet, {label} masqué en texte relié à son étiquette', r == 'ok', r)
        axe_check(pg, 'fenêtre du projet, montants masqués')
        esc()
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget')
        check('masquage : onglet Budget masqué', '€' not in sp(pg.inner_text('#bud-tiles')) and '••••' in pg.inner_text('#bud-tiles'))
        check('masquage : tableau des catégories masqué', '400' not in sp(pg.inner_text('#bud-cats')))
        axe_check(pg, 'onglet Budget, montants masqués')
        esc()
        pg.reload(); pg.wait_for_selector('#task-rows tr')
        check('masquage mémorisé après rechargement', pg.get_attribute('#btn-mask', 'aria-pressed') == 'true')
        pg.click('#btn-mask')
        load('budget.json')
        check('démasqué : les montants reviennent', '100,00 € / 90,00 €' in cell('T1'), cell('T1'))

        # ── Baselines (EF-121, R-75) ─────────────────────────────────────────────────────────
        pg.click('button[data-click="openBaselines"]'); btn('Capturer')
        esc()
        open_task('T2'); pg.fill('#f-budget', '350'); pg.click('#edit-form button[type=submit]')
        pg.click('button[data-click="openBaselines"]')
        bl = sp(pg.inner_text('#bl-win'))
        check('R-75 : BAC de la baseline 400,00 € et BAC du projet 450,00 €', '400,00 €' in bl and '450,00 €' in bl, bl)
        axe_check(pg, 'fenêtre des baselines avec la colonne BAC')
        esc()

        # ── Rapport (EF-120, EF-124) ─────────────────────────────────────────────────────────
        pg.click('button[data-click="openReport"]')
        check('rapport : la case « Inclure les montants » est décochée', not pg.is_checked('#rep-amounts'))
        check('rapport : sans la case, aucun bloc Budget', pg.locator('#report-preview .rep-budget').count() == 0)
        evr = sp(pg.inner_text('#report-preview .rep-evm'))
        check('R-88 rapport sans montants : CPI et SPI présents, aucun montant', 'CPI' in evr and 'SPI' in evr and '€' not in evr and 'PV' not in evr, evr)
        pg.check('#rep-amounts')
        evr = sp(pg.inner_text('#report-preview .rep-evm'))
        check('R-88 rapport avec montants : PV, EV, AC en plus', 'PV' in evr and 'EV' in evr and '€' in evr, evr)
        rep = sp(pg.inner_text('#report-preview .rep-budget'))
        check('rapport : BAC, provision, budget total, coût réel, reste', all(x in rep for x in ['450,00 €', '40,00 €', '490,00 €', '190,00 €', '300,00 €']), rep)
        pg.select_option('#rep-bl', 'B1')
        check('rapport : variation du BAC avec la baseline (+50,00 €)', '+50,00 €' in sp(pg.inner_text('#report-preview .rep-budget')), sp(pg.inner_text('#report-preview .rep-budget')))
        axe_check(pg, 'rapport avec le bloc Budget')
        esc()
        pg.click('button[data-click="openReport"]')
        check('rapport rouvert : case décochée de nouveau', not pg.is_checked('#rep-amounts'))
        esc()

        # ── Export sans montants (EF-124, R-76) ──────────────────────────────────────────────
        def export(fmt, amounts):
            open_disc(pg, '#btn-file'); pg.click('button[data-click="exportFile"]')
            pg.check(f'#exp-f-{fmt}')
            check(f'R-76 : case « Inclure les montants » décochée à l\'ouverture ({fmt}, {"cochée" if amounts else "défaut"})', not pg.is_checked('#exp-amounts'))
            if amounts:
                pg.check('#exp-amounts')
            with pg.expect_download() as dl:
                btn('Exporter')
            path = dl.value.path()
            return Path(path).read_bytes() if fmt == 'xlsx' else Path(path).read_text(encoding='utf-8')

        open_disc(pg, '#btn-file'); pg.click('button[data-click="exportFile"]')
        axe_check(pg, "fenêtre d'export avec « Inclure les montants »")
        esc()
        j0 = export('json', False)
        check('R-76 : JSON sans montants : aucun champ budget, actual, provision', not any(k in j0 for k in ['"budget"', '"actual"', '"provision"']) and '"currency"' in j0)
        j1 = json.loads(export('json', True))
        check('R-76 : JSON avec montants : en centimes', j1['provision'] == 4000 and j1['tasks'][0]['budget'] == 10000 and j1['tasks'][1]['budget'] == 35000, j1['tasks'][0])
        c0 = export('csv', False)
        check('R-76 : CSV sans montants : aucune colonne', 'Budget' not in c0 and 'Coût réel' not in c0)
        c1 = export('csv', True)
        check('R-76 : CSV avec montants : deux décimales', 'Budget;Coût réel' in c1 and '100.00;90.00' in c1, c1[:300])

        # ── Import d'un tableur (RG-42) ──────────────────────────────────────────────────────
        pg.set_input_files('#file-input', files['sheet.csv']); pg.wait_for_selector('#wiz-header')
        btn('Suivant')
        check('assistant : colonnes Budget et Coût réel reconnues', pg.input_value('#wiz-map-budget') == '2' and pg.input_value('#wiz-map-actual') == '3')
        btn('Suivant')
        warn = sp(pg.inner_text('#wiz-warnings'))
        check('assistant : montants invalides signalés (abc, 99,999)', 'abc' in warn and '99,999' in warn, warn)
        axe_check(pg, "assistant d'import avec montants ignorés")
        btn('Importer')
        pg.wait_for_timeout(200)
        un = [r for r in pg.query_selector_all('#task-rows tr[data-id]') if 'Un' in r.inner_text()]
        check('import : « 1 234,56 » lu en centimes', un and '1 234,56 €' in sp(un[0].query_selector_all('td.money')[0].inner_text()) and '10,00 €' in sp(un[0].query_selector_all('td.money')[1].inner_text()), [sp(r.inner_text()) for r in un])

        # ── Modification en masse (EF-116) ───────────────────────────────────────────────────
        load('budget.json')
        pg.click('#task-rows tr[data-id="T1"] button.select', modifiers=['Control'])
        pg.click('#task-rows tr[data-id="T2"] button.select', modifiers=['Control'])
        pg.click('#selbar button:has-text("Modifier en masse")')
        pg.fill('#bk-budget', '10'); btn('Appliquer')
        check('masse : budget fixé pour les tâches sélectionnées', '10,00 € /' in cell('T1') and '10,00 € /' in cell('T2'), (cell('T1'), cell('T2')))

        # ── Fichiers refusés (R-77) ──────────────────────────────────────────────────────────
        before = cell('T1')
        for name in ['neg.json', 'milestone.json']:
            pg.set_input_files('#file-input', files[name]); pg.wait_for_timeout(300)
            msg = sp(pg.locator('dialog[open]').last.inner_text()) if pg.locator('dialog[open]').count() else ''
            check(f'R-77 : {name} refusé, projet ouvert intact', ('Tâche n° 1' in msg) and cell('T1') == before, msg)
            while pg.locator('dialog[open]').count():
                esc()

        # ── Anglais ──────────────────────────────────────────────────────────────────────────
        pg.click('#btn-lang'); pg.wait_for_timeout(150)
        check('anglais : symbole avant le montant et séparateurs anglais', '€10.00 / €' in cell('T1'), cell('T1'))
        check('anglais : bouton « Hide amounts »', 'Hide amounts' in pg.inner_text('#btn-mask'))
        pg.click('#btn-lang')

        # ── Dupliquer conserve les montants (la copie en texte n'en contient pas) ─────────────────
        load('budget.json')
        pg.click('#task-rows tr[data-id="T1"] button.select'); pg.keyboard.press('Escape')
        pg.focus('#task-rows tr[data-id="T1"] button.select')
        pg.keyboard.press('Control+d')
        pg.wait_for_timeout(200)
        n = pg.evaluate("[...document.querySelectorAll('#task-rows tr[data-id]')].filter(tr => { const c = [...tr.querySelectorAll('td.money')].map(td => td.textContent.replace(/\\u00a0/g, ' ')); return c.length === 2 && c[0].startsWith('100,00 €') && c[1].includes('90,00'); }).length")
        check('dupliquer une tâche conserve son budget et son coût réel', n == 2, n)

        # ── Fichiers d'essai de la recette manuelle (docs/recette-manuelle.md) ────────────────────
        fx = Path(__file__).resolve().parent / 'fixtures'
        def load_fx(name):
            pg.set_input_files('#file-input', str(fx / name))
            pg.wait_for_selector('dialog[open]')
            for _ in range(2):
                b = pg.locator('dialog[open]').last.locator('button:has-text("Remplacer le projet ouvert")')
                if b.count():
                    b.first.click()
                    pg.wait_for_timeout(120)
            pg.wait_for_timeout(150)
        load_fx('budget-base.json')
        check('recette : budget-base.json', cell('T1') == '100,00 € / 90,00 €' and cell('T2') == '300,00 € / 100,00 €' and cell('J') == '', (cell('T1'), cell('T2')))
        load_fx('budget-montants-geants.json')
        check('recette : montants géants en forme compacte', [cell(i) for i in ['T1', 'T2', 'T3', 'T4', 'T5']] ==
              ['999 999,99 € / 0,00 €', '1 M € / 1,23 M €', '1,23 M € / 0,00 €', '2,5 Md € / 0,00 €', '50 Md € / 50 Md €'], [cell(i) for i in ['T1', 'T2', 'T3', 'T4', 'T5']])
        load_fx('budget-avec-baseline.json')
        pg.click('button[data-click="openBaselines"]')
        bl = sp(pg.inner_text('#bl-win'))
        check('recette : budget-avec-baseline.json (BAC 400,00 et 450,00)', '400,00 €' in bl and '450,00 €' in bl, bl)
        esc()
        load_fx('budget-sans-montant.json')
        pg.click('button[data-click="openDashboard"]')
        check('recette : budget-sans-montant.json sans onglet Budget', pg.locator('#dtab-budget').count() == 0)
        esc()
        load_fx('projet-atlas-budget.json')
        check('recette : Atlas, lignes et récapitulatives', cell('A2') == '8 000,00 € / 9 200,00 €' and cell('F1') == '1,5 M € / 0,00 €' and cell('P1') == '19 300,00 € / 18 800,00 €' and cell('P3') == '189 000,00 € / 0,00 €', [cell(i) for i in ['A2', 'F1', 'P1', 'P3']])
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget')
        tiles = sp(pg.inner_text('#bud-tiles'))
        check('recette : Atlas, onglet Budget', all(x in tiles for x in ['1 836 700,00 €', '15 000,00 €', '1 851 700,00 €', '26 100,00 €', '1 825 600,00 €']), tiles)
        esc()
        pg.click('button[data-click="openBaselines"]')
        bl = sp(pg.inner_text('#bl-win'))
        check('recette : Atlas, BAC de la baseline 1 831 700,00 et du projet 1 836 700,00', '1 831 700,00 €' in bl and '1 836 700,00 €' in bl, bl)
        esc()
        for name, needle in [('refus-montant-negatif.json', 'budget'), ('refus-montant-trop-grand.json', 'budget'), ('refus-jalon-avec-montant.json', 'jalon')]:
            pg.set_input_files('#file-input', str(fx / name)); pg.wait_for_selector('dialog[open]')
            msg = sp(pg.locator('dialog[open]').last.inner_text())
            check(f'recette : {name} refusé', needle in msg and 'Tâche n° 1' in msg, msg)
            while pg.locator('dialog[open]').count():
                esc()

        # ── Aucun montant ne déborde dans l'onglet Budget, à toutes les largeurs (EX-04) ──────────
        OVERFLOW = """() => {
          const bad = [];
          document.querySelectorAll('#bud-tiles .tile').forEach(t => {
            const dd = t.querySelector('dd');
            if (dd.scrollWidth > dd.clientWidth + 1 || dd.getBoundingClientRect().right > t.getBoundingClientRect().right + 1) bad.push(t.querySelector('dt').textContent);
          });
          const svg = document.querySelector('svg.scurve'), vb = svg.viewBox.baseVal;
          svg.querySelectorAll('text').forEach(n => { const b = n.getBBox(); if (b.x < -0.5 || b.x + b.width > vb.width + 0.5) bad.push(n.textContent); });
          const dlg = document.querySelector('dialog[open]');
          if (dlg.scrollWidth > dlg.clientWidth + 1) bad.push('fenêtre');
          return bad;
        }"""
        for fx_name in ['projet-atlas-budget.json', 'budget-montants-geants.json']:
            load_fx(fx_name)
            for width in [1500, 900, 600, 380]:
                pg.set_viewport_size({'width': width, 'height': 900})
                pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget')
                bad = pg.evaluate(OVERFLOW)
                check(f'EX-04 : onglet Budget sans débordement ({fx_name}, {width} px)', not bad, bad)
                esc()
        # Recette Taux 7 (7 décembre 2026) : sur grand écran, les longs paragraphes élargissaient la fenêtre à tout l'écran
        # et le graphique devenait démesuré. Sans tableau large, la fenêtre garde sa largeur de base (900 px).
        # La fenêtre est en « fit-content » : sa largeur exacte suit les polices du système (908 px sous Firefox Linux
        # en CI, 7 décembre 2026). Le défaut visé l'étirait vers 1900 px : une marge de 30 px suffit à le détecter.
        # La courbe en S occupe la fenêtre moins ses marges intérieures (environ 40 px), d'où 900 px au plus.
        pg.set_viewport_size({'width': 1900, 'height': 1000})
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget')
        dims = pg.evaluate("(() => { const d = document.querySelector('dialog[open]'); return [Math.round(d.getBoundingClientRect().width), Math.round(d.querySelector('svg.scurve').getBoundingClientRect().width)]; })()")
        check('écran 1900 px : le tableau de bord garde 900 px et la courbe en S reste lisible (pas étirée à tout l\'écran)', dims[0] <= 930 and dims[1] <= 900, dims)
        # Recette Taux 10 (7 décembre 2026) : les graphiques ne doivent pas non plus rapetisser, ni les légendes se chevaucher.
        geo = pg.evaluate("""(() => { const d = document.querySelector('dialog[open]'), sz = s => { const r = d.querySelector(s).getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; };
          const lis = [...d.querySelectorAll('.chart-legend li')].map(l => l.getBoundingClientRect());
          return { scurve: sz('svg.scurve'), cpispi: sz('svg.cpispi'), overlap: lis.some((l, i) => i && l.top === lis[i - 1].top && l.left < lis[i - 1].right) }; })()""")
        check('les graphiques gardent leur taille (courbe en S au moins 800 × 290, CPI / SPI au moins 400 × 330) et la légende ne se chevauche pas',
              geo['scurve'][0] >= 800 and geo['scurve'][1] >= 290 and geo['cpispi'][0] >= 400 and geo['cpispi'][1] >= 330 and not geo['overlap'], geo)
        esc()
        pg.set_viewport_size({'width': 1500, 'height': 950})

        # EX-29 : barres de défilement horizontales toujours visibles, défilement vertical commun.
        load_fx('projet-atlas-budget.json')
        pg.evaluate('window.scrollTo(0, 0)')
        geo = pg.evaluate("""() => { const f = id => { const e = document.getElementById(id), r = e.getBoundingClientRect();
          return { bottom: Math.round(r.bottom), ox: getComputedStyle(e).overflowX, tall: e.scrollHeight > e.clientHeight }; };
          return { list: f('list'), gantt: f('gantt'), vh: innerHeight }; }""")
        check('EX-29 : le bas de la liste et du Gantt (barres horizontales) est visible en haut de page',
              geo['list']['bottom'] <= geo['vh'] and geo['gantt']['bottom'] <= geo['vh'], geo)
        check('EX-29 : défilement horizontal toujours proposé sur la liste et sur le Gantt', geo['list']['ox'] == 'scroll' and geo['gantt']['ox'] == 'scroll', geo)
        pg.evaluate("document.getElementById('list').scrollTop = 150")
        pg.wait_for_timeout(150)
        check('EX-29 : le Gantt suit le défilement vertical de la liste', pg.evaluate("document.getElementById('gantt').scrollTop") == 150)
        pg.evaluate("document.getElementById('gantt').scrollTop = 60")
        pg.wait_for_timeout(150)
        check('EX-29 : la liste suit le défilement vertical du Gantt', pg.evaluate("document.getElementById('list').scrollTop") == 60)
        head_top = pg.evaluate("document.querySelector('#gantt .g-head').getBoundingClientRect().top - document.getElementById('gantt').getBoundingClientRect().top")
        check("EX-29 : l'en-tête du Gantt reste en haut pendant le défilement", abs(head_top) <= 1, head_top)
        pg.evaluate("document.getElementById('list').scrollTop = 0")

        # Remarques de recette G1 à G6 : colonnes de dates, sélection à la saisie, niveaux, zoom.
        heads = pg.evaluate("[...document.querySelectorAll('#tasks-table thead th')].map(x => x.textContent.trim())")
        check('colonnes Début, Fin, Début réel et Fin réel dans la liste', all(x in heads for x in ['Début', 'Fin', 'Début réel', 'Fin réel']), heads)
        cells = pg.evaluate("[...document.querySelectorAll('#task-rows tr[data-id=\"A1\"] td')].map(x => x.textContent.replace(/\\s+/g, ' ').trim())")
        i0 = heads.index('Début')
        check('A1 : dates prévues et réelles affichées', cells[i0:i0 + 4] == ['07/09/2026', '08/09/2026', '07/09/2026', '08/09/2026'], cells)
        a2 = pg.evaluate("[...document.querySelectorAll('#task-rows tr[data-id=\"A2\"] td')].map(x => x.textContent.trim())")
        check('A2 : date réelle de début vide, de fin renseignée', a2[i0 + 2] == '' and a2[i0 + 3] == '21/09/2026', a2)
        pg.click('#task-rows tr[data-id="A1"] button.select')
        pg.wait_for_selector('#f-name')
        pg.click('#f-name')
        sel = pg.evaluate("(() => { const e = document.getElementById('f-name'); return [e.selectionStart, e.selectionEnd, e.value.length]; })()")
        check('saisie : le texte existant est sélectionné au focus (clic compris)', sel[0] == 0 and sel[1] == sel[2] > 0, sel)
        pg.keyboard.type('Z')
        check('saisie : le premier caractère remplace le texte existant', pg.input_value('#f-name') == 'Z')
        esc()
        pg.keyboard.press('Escape')
        deep = {'format': 3, 'name': 'Profond', 'projectStart': '2026-01-05', 'tasks': [
            {'id': 'S1', 'name': 'N1', 'type': 'summary'}, {'id': 'S2', 'name': 'N2', 'type': 'summary', 'parent': 'S1'},
            {'id': 'S3', 'name': 'N3', 'type': 'summary', 'parent': 'S2'}, {'id': 'S4', 'name': 'N4', 'type': 'summary', 'parent': 'S3'},
            {'id': 'S5', 'name': 'N5', 'type': 'summary', 'parent': 'S4'}, {'id': 'S6', 'name': 'N6', 'type': 'summary', 'parent': 'S5'}, {'id': 'T', 'name': 'Feuille', 'dur': 2, 'parent': 'S5'}]}
        (tmp / 'deep.json').write_text(json.dumps(deep), encoding='utf-8')
        pg.set_input_files('#file-input', str(tmp / 'deep.json'))
        pg.wait_for_selector('dialog[open]')
        for _ in range(2):
            b = pg.locator('dialog[open]').last.locator('button:has-text("Remplacer le projet ouvert")')
            if b.count():
                b.first.click(); pg.wait_for_timeout(120)
        pg.wait_for_timeout(150)
        n0 = pg.locator('#task-rows tr[data-id]').count()
        pg.click('#task-rows tr[data-id="S6"] button.select')
        pg.click('button[data-click="addTask"][data-arg="summary"]')
        pg.wait_for_selector('dialog[open]')
        check('sixième niveau : refus avec message, aucune ligne créée', 'niveaux' in pg.inner_text('dialog[open]') and pg.locator('#task-rows tr[data-id]').count() == n0, pg.inner_text('dialog[open]'))
        esc()
        pg.click('#task-rows tr[data-id="S5"] button.select')
        pg.click('button[data-click="addTask"][data-arg="summary"]')
        pg.wait_for_timeout(150)
        check('dernier niveau permis encore accepté', pg.locator('#task-rows tr[data-id]').count() == n0 + 1)
        esc()
        pg.keyboard.press('Escape')
        for _ in range(16):
            pg.click('#btn-zoom-in') if pg.locator('#btn-zoom-in').count() else pg.click('#viewbar button[data-click="zoom"][data-arg="1"]')
        check('zoom jusqu\'à 400 %', '400' in pg.inner_text('#zoom-level'), pg.inner_text('#zoom-level'))
        for _ in range(4):
            pg.click('#viewbar button[data-click="zoom"][data-arg="1"]')
        check('zoom plafonné à 400 %', '400' in pg.inner_text('#zoom-level'))
        load_fx('projet-atlas-budget.json')
        zbtn = '#viewbar button[data-click="zoom"]'
        pg.click(f'{zbtn}[data-arg="0"]')
        for pct, clicks in [(100, 0), (60, 2), (40, 1), (20, 2)]:
            for _ in range(clicks):
                pg.click(f'{zbtn}[data-arg="-1"]')
            clipped = pg.evaluate("[...document.querySelectorAll('#gantt .g-col.month')].filter(c => c.textContent && c.scrollWidth > c.clientWidth + 1).map(c => c.textContent)")
            labels = pg.evaluate("[...document.querySelectorAll('#gantt .g-col.month')].filter(c => c.textContent).length")
            check(f'libellés de mois lisibles à {pct} % (aucun coupé, au moins un affiché)', not clipped and labels > 0, clipped)
        pg.click(f'{zbtn}[data-arg="0"]')

        # Remarque de recette G8 étape 4 : étiquettes affichées sous forme de pastilles, jamais « [object HTMLSpanElement] ».
        load_fx('projet-exemple.json')
        pg.check('#show-tags')
        pg.wait_for_timeout(150)
        tag_info = pg.evaluate("({ pills: [...document.querySelectorAll('#task-rows .tag-pill')].map(x => x.textContent), t3: document.querySelector('#task-rows tr[data-id=\"T3\"] td.name').textContent })")
        check('étiquettes : pastilles « cadrage » et « lot 1 » dans la liste', tag_info['pills'] == ['cadrage', 'lot 1'], tag_info)
        check('étiquettes : aucun « [object » affiché', '[object' not in tag_info['t3'], tag_info['t3'])
        pg.uncheck('#show-tags')
        load_fx('projet-atlas-budget.json')

        # Remarques de recette G9 étape 5 et fiche d'édition : message visible, titre et boutons toujours à l'écran.
        load_fx('projet-retard.json')
        pg.set_viewport_size({'width': 1500, 'height': 480})
        pg.click('#task-rows tr[data-id="C"] button.select')
        pg.wait_for_selector('#f-name')
        lay = pg.evaluate("""() => { const e = document.getElementById('editor').getBoundingClientRect(), h2 = document.getElementById('editor-title').getBoundingClientRect(),
          sv = document.querySelector('#edit-form button[type=submit]').getBoundingClientRect(), f = document.getElementById('edit-fields');
          return { vh: innerHeight, top: Math.round(h2.top), saveBottom: Math.round(sv.bottom), scroll: f.scrollHeight > f.clientHeight, eb: Math.round(e.bottom) }; }""")
        check('fiche : titre en haut et bouton Enregistrer visibles sur une fenêtre basse', lay['top'] >= 0 and lay['saveBottom'] <= lay['vh'] and lay['scroll'], lay)
        pg.evaluate("document.getElementById('edit-fields').scrollTop = 9999")
        after = pg.evaluate("({ top: Math.round(document.getElementById('editor-title').getBoundingClientRect().top), saveBottom: Math.round(document.querySelector('#edit-form button[type=submit]').getBoundingClientRect().bottom), vh: innerHeight })")
        check('fiche : titre et boutons restent en place pendant le défilement des champs', after['top'] >= 0 and after['saveBottom'] <= after['vh'], after)
        pg.evaluate("document.getElementById('edit-fields').scrollTop = 0")
        pg.fill('#f-realEnd', '2026-09-10')
        pg.click('#edit-form button[type=submit]')
        pg.wait_for_timeout(200)
        pg.click('#task-rows tr[data-id="C"] button.select')
        pg.wait_for_selector('#f-name')
        pg.fill('#f-pct', '50')
        pg.click('#edit-form button[type=submit]')
        pg.wait_for_timeout(200)
        vis = pg.evaluate("(() => { const t = document.getElementById('toast'); return t.hidden ? '' : t.textContent; })()")
        check('G9-5 : message visible quand la fin réelle est effacée (avancement sous 100 %)', 'fin réelle' in vis.lower() or 'finish' in vis.lower(), vis)
        pg.set_viewport_size({'width': 1500, 'height': 950})
        load_fx('projet-atlas-budget.json')

        # Remarques de recette G11 étape 7 : fenêtres d'impression et d'export sans défilement horizontal.
        for width in [1500, 900, 400]:
            pg.set_viewport_size({'width': width, 'height': 800})
            for opener, label in [('button[data-click="openPrint"]', 'impression'), ('button:has-text("Exporter")', 'export')]:
                if label == 'export':
                    open_disc(pg, '#btn-file')
                pg.click(opener)
                if label == 'export':
                    pg.check('#exp-f-png')
                over = pg.evaluate("(() => { const d = document.querySelector('dialog[open]'); return d.scrollWidth - d.clientWidth; })()")
                check(f'fenêtre d\'{label} sans défilement horizontal ({width} px)', over <= 1, over)
                esc()
        pg.set_viewport_size({'width': 1500, 'height': 950})

        # Sauvegarde automatique : écriture immédiate à la fermeture (G13 étape 6), sans attendre 5 secondes.
        pg.click('#btn-settings'); pg.check('#set-auto')
        pg.locator('dialog[open] button:has-text("Activer")').click(); pg.wait_for_timeout(150)
        check('activation : message visible', 'Sauvegarde automatique activée' in pg.inner_text('#toast'))
        pg.locator('dialog[open] button:has-text("Fermer")').click(); pg.wait_for_timeout(100)
        pg.click('button[data-click="addTask"][data-arg="task"]'); pg.fill('#f-name', 'Tâche auto'); pg.click('#edit-form button[type=submit]')
        pg.evaluate("window.dispatchEvent(new Event('pagehide'))")
        stored_keys = pg.evaluate("Object.keys(localStorage).filter(k => k.startsWith('ganttpro.rec.'))")
        check('fermeture : copie de récupération écrite aussitôt (sans attendre 5 s)', len(stored_keys) == 1, stored_keys)
        pg.click('#btn-settings'); pg.uncheck('#set-auto'); pg.wait_for_timeout(100)
        pg.keyboard.press('Escape')
        load_fx('projet-atlas-budget.json')

        # Titres de colonnes jamais coupés, même colonnes réduites au minimum (capture de recette G8).
        clip_js = "[...document.querySelectorAll('#tasks-table thead th')].filter(t => t.scrollWidth > t.clientWidth + 1).map(t => t.textContent.trim())"
        check('titres de colonnes entiers à largeur automatique', pg.evaluate(clip_js) == [], pg.evaluate(clip_js))
        for key in ['dur', 'start', 'rstart', 'deps', 'res', 'status', 'budget', 'actual']:
            sep = pg.locator(f'#tasks-table .col-resize[data-col="{key}"]')
            sep.focus()
            for _ in range(40):
                pg.keyboard.press('ArrowLeft')
        check('titres de colonnes entiers même colonnes réduites au minimum', pg.evaluate(clip_js) == [], pg.evaluate(clip_js))
        open_disc(pg, '#btn-cols-menu'); pg.click('button:has-text("Largeurs par défaut")')

        # EX-30 : l'impression ne perd aucune information (bandes de pages, colonnes Début / Fin / Dépendances, textes non coupés).
        pg.evaluate('window.print = () => {}')
        for scale, orient in [('fit', 'landscape'), ('zoom', 'landscape'), ('zoom', 'portrait')]:
            pg.click('button[data-click="openPrint"]')
            pg.check(f'#pr-scale-{scale}'); pg.check(f'#pr-orient-{orient}')
            pg.click('dialog[open] button:has-text("Imprimer")')
            pg.wait_for_timeout(200)
            pg.emulate_media(media='print')
            info = pg.evaluate("""() => { const ts = [...document.querySelectorAll('#print-area table.print-gantt')]; const bad = [];
              ts.forEach(t => t.querySelectorAll('td, th').forEach(c => { if (c.scrollWidth > c.clientWidth + 1) bad.push(c.textContent.slice(0, 20)); }));
              return { n: ts.length, heads: [...ts[0].querySelectorAll('thead th')].map(x => x.textContent), caps: ts.map(t => t.querySelector('caption').textContent),
                rows: ts.map(t => t.querySelectorAll('tbody tr').length), bad }; }""")
            colors = pg.evaluate("""() => { const bars = [...document.querySelectorAll('#print-area .pg-bar.task')];
              const ok = bars.filter(b => { const c = getComputedStyle(b).backgroundColor; return c && c !== 'rgba(0, 0, 0, 0)' && c !== 'rgb(255, 255, 255)'; }).length;
              const crit = [...document.querySelectorAll('#print-area .pg-bar.critical')].filter(b => getComputedStyle(b).borderTopColor === 'rgb(176, 0, 32)' && getComputedStyle(b).backgroundImage !== 'none').length;
              return { bars: bars.length, colored: ok, crit }; }""")
            pg.emulate_media(media='screen')
            tag = f'{scale}, {orient}'
            check(f'EX-32 : barres imprimées en couleur ({tag})', colors['bars'] > 0 and colors['colored'] == colors['bars'], colors)
            check(f'EX-32 : tâches critiques repérables sans couleur (contour épais et hachures) ({tag})', colors['crit'] > 0, colors)
            check(f'EX-32 : colonne Catégorie imprimée ({tag})', 'Catégorie' in sp(' '.join(info['heads'])), info['heads'])
            check(f'EX-30 : colonnes Début, Fin et Dépendances imprimées ({tag})', all(x in sp(' '.join(info['heads'])) for x in ['Début', 'Fin', 'Dépendances']), info['heads'])
            check(f'EX-30 : aucun texte coupé à l\'impression ({tag})', not info['bad'], info['bad'])
            check(f'EX-30 : toutes les lignes sur chaque bande ({tag})', len(set(info['rows'])) == 1 and info['rows'][0] >= 40, info['rows'])
            if scale == 'fit':
                check('EX-30 : « Ajuster » = une seule bande', info['n'] == 1, info['n'])
            else:
                check(f'EX-30 : « Zoom actuel » découpé en bandes numérotées ({tag})', info['n'] > 1 and all(f'partie {i + 1} sur {info["n"]}' in c for i, c in enumerate(info['caps'])), info['caps'])
            pg.wait_for_timeout(1800)
            check(f'EX-30 : nettoyage après impression ({tag})', pg.evaluate("!document.body.classList.contains('printing')"))


        # Courbe des coûts : « aujourd'hui » au-delà de la grille, tâche terminée à 500 € ; option tâches en cours ; bouton des montants dans les fenêtres.
        last_real = lambda: sp(pg.evaluate("[...document.querySelectorAll('#bud-values tbody tr')].pop().textContent"))
        def show_values():
            if not pg.locator('#bud-values').count():
                pg.click('[data-click="dashCostValues"]')
        load_fx('budget-courbe-terminee.json')
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget'); show_values()
        check('courbe : la tâche terminée (500 €) apparaît dans le réel de la dernière période', '590,00' in last_real(), last_real())
        esc()
        load_fx('budget-base.json')
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget'); show_values()
        check('courbe : sans l\'option, le coût des tâches en cours n\'est pas dans le réel', '190,00' not in last_real() and '90,00' in last_real(), last_real())
        check('courbe : case « Inclure le coût réel des tâches en cours » décochée par défaut', not pg.is_checked('#bud-ongoing'))
        pg.check('#bud-ongoing')
        check('courbe : avec l\'option, le coût engagé des tâches en cours est ajouté', '190,00' in last_real(), last_real())
        check('courbe : l\'option change la note explicative', 'période en cours' in sp(pg.inner_text('#dpanel .hint:last-of-type')) or 'période en cours' in sp(pg.inner_text('#dpanel')))
        check('courbe : le focus reste sur la case', pg.evaluate("document.activeElement.id") == 'bud-ongoing')
        esc()
        for label, opener in [('tableau de bord', 'openDashboard'), ('baselines', 'openBaselines'), ('rapport', 'openReport')]:
            pg.click(f'button[data-click="{opener}"]')
            if opener == 'openDashboard': pg.click('#dtab-budget')
            btn = pg.locator('dialog[open] button.dlg-mask')
            check(f'bouton « Masquer les montants » dans la fenêtre {label}', btn.count() == 1 and btn.get_attribute('aria-pressed') == 'false')
            btn.click(); pg.wait_for_timeout(120)
            check(f'masquage depuis la fenêtre {label} : bouton enfoncé, focus conservé', btn.get_attribute('aria-pressed') == 'true' and pg.evaluate("document.activeElement.classList.contains('dlg-mask')"))
            body = sp(pg.inner_text('dialog[open]'))
            check(f'masquage depuis la fenêtre {label} : aucun montant en clair', not re.search(r'\d[\d\s]*,\d\d\s?€', body), body[:200])
            check(f'masquage depuis la fenêtre {label} : la barre du haut suit', pg.get_attribute('#btn-mask', 'aria-pressed') == 'true')
            pg.locator('dialog[open] button.dlg-mask').click(); pg.wait_for_timeout(120)
            check(f'démasquage depuis la fenêtre {label}', pg.get_attribute('#btn-mask', 'aria-pressed') == 'false')
            esc()

        # ── Étape B, baselines : dix au plus, trois affichées par vue, initiale, référence (EF-131 à EF-133, R-85, R-86) ──
        def press(label):
            pg.locator('dialog[open]').last.locator(f'button:has-text("{label}")').first.click()
            pg.wait_for_timeout(80)
        load_fx('budget-base.json')
        pg.click('button[data-click="openBaselines"]')
        for _ in range(4): press('Capturer')
        rows = pg.locator('#bl-win tbody tr')
        check('R-85 : quatre baselines capturées', rows.count() == 4, rows.count())
        check('R-85 : seule la première porte la pastille « Initiale »', pg.locator('#bl-win .tag-pill').count() == 1 and 'Initiale' in rows.nth(0).inner_text())
        shown = lambda k: pg.locator(f'#bl-win tbody input[id^="bl{k}-"]:checked').count()
        check('R-85 : trois baselines affichées au plus sur le Gantt et sur la courbe', shown('g') == 3 and shown('s') == 3, (shown('g'), shown('s')))
        check('R-85 : la quatrième capturée n\'est pas affichée, et un message le dit', not pg.is_checked('#blg-B4') and not pg.is_checked('#bls-B4') and 'pas affichée' in sp(pg.inner_text('#toast')), sp(pg.inner_text('#toast')))
        check('R-85 : le compteur d\'affichage donne 3 sur 3', '3 sur 3 sur le Gantt' in sp(pg.inner_text('#bl-shown')), sp(pg.inner_text('#bl-shown')))
        pg.click('#blg-B4'); pg.wait_for_timeout(80)
        check('R-85 : cocher une quatrième est refusé, la case se décoche', not pg.is_checked('#blg-B4'))
        check('R-85 : un message l\'explique', 'Trois baselines au plus' in sp(pg.inner_text('#toast')), sp(pg.inner_text('#toast')))
        pg.uncheck('#blg-B1'); pg.check('#blg-B4'); pg.wait_for_timeout(80)
        check('R-85 : décocher une baseline libère une place sur le Gantt', pg.is_checked('#blg-B4') and not pg.is_checked('#blg-B1') and shown('g') == 3)
        for _ in range(6): press('Capturer')
        check('R-85 : dix baselines au plus', pg.locator('#bl-win tbody tr').count() == 10)
        press('Capturer')
        check('R-85 : la onzième est refusée avec un message', pg.locator('#bl-win tbody tr').count() == 10 and '10 baselines au plus' in sp(pg.inner_text('dialog[open]:last-of-type')), sp(pg.inner_text('dialog[open]:last-of-type'))[:200])
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
        check('R-86 : la référence de la valeur acquise est la baseline initiale par défaut', pg.is_checked('#blr-B1') and pg.locator('#bl-win input[name="bl-ref"]:checked').count() == 1)
        pg.check('#blr-B3'); pg.wait_for_timeout(100)
        check('R-86 : le choix d\'une autre référence est pris en compte, le focus reste sur la case', pg.is_checked('#blr-B3') and pg.evaluate("document.activeElement.id") == 'blr-B3')
        check('R-86 : le choix est annulable (Annuler de la barre du haut)', not pg.is_disabled('#btn-undo'))
        axe_check(pg, 'fenêtre des baselines avec dix baselines et la référence')
        # Supprimer la baseline initiale : confirmation renforcée, « Annuler » par défaut.
        pg.click('#bl-win button:has-text("Supprimer Baseline 1")'); pg.wait_for_timeout(100)
        dlg = sp(pg.inner_text('dialog[open]:last-of-type'))
        check('R-85 : la suppression de la baseline initiale demande une confirmation qui explique pourquoi elle compte', 'référence d\'origine' in dlg and 'initiale' in dlg, dlg[:200])
        check('R-85 : « Annuler » a le focus par défaut dans cette confirmation', pg.evaluate("document.activeElement.textContent.trim()") == 'Annuler')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
        check('R-85 : après refus, la baseline initiale est toujours là', pg.locator('#bl-win tbody tr').count() == 10)
        pg.click('#bl-win button:has-text("Supprimer Baseline 1")'); pg.wait_for_timeout(100)
        pg.locator('dialog[open]').last.locator('button:has-text("Supprimer")').click(); pg.wait_for_timeout(120)
        check('R-85 : après confirmation, elle est supprimée', pg.locator('#bl-win tbody tr').count() == 9 and pg.locator('#bl-win .tag-pill').count() == 0)
        check('R-86 : la référence choisie (Baseline 3) est conservée', pg.is_checked('#blr-B3'))
        pg.click('#bl-win button:has-text("Supprimer Baseline 3")'); pg.wait_for_timeout(100)
        pg.locator('dialog[open]').last.locator('button:has-text("Supprimer")').click(); pg.wait_for_timeout(120)
        check('R-86 : la référence supprimée retombe sur la première baseline restante', pg.locator('#bl-win input[name="bl-ref"]:checked').count() == 1 and pg.is_checked('#blr-B2'))
        esc()

        # ── Étape B : valeur acquise (R-80 à R-88) ─────────────────────────────────────────────
        load('budget.json')
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget')
        evm = sp(pg.inner_text('#evm-tiles'))
        check('R-80 : PV 100,00, EV 220,00, AC 190,00 (aujourd\'hui = 14/01/2026, palier)', all(x in evm for x in ['100,00 €', '220,00 €', '190,00 €']), evm)
        check('R-80 : CV 30,00, SV 120,00, CPI 1,16, SPI 2,20', all(x in evm for x in ['30,00 €', '120,00 €', '1,16', '2,20']), evm)
        check('R-82 : voyant en toutes lettres (forme + texte)', 'conforme' in evm, evm)
        check('R-80 : la référence indique le planning actuel (aucune baseline)', 'planning actuel' in sp(pg.inner_text('#evm-ref')))
        eac = sp(pg.inner_text('#evm-eac'))
        check('R-81 : BAC / CPI = 400 x 190 / 220 = 345,45 €, AC + BAC − EV = 370,00 €', '345,45 €' in eac and '370,00 €' in eac, eac)
        check('R-81 : sans ETC, l\'hypothèse AC + ETC est non calculable avec sa raison', 'non calculable' in eac and 'reste à faire' in eac, eac)
        check('diagramme CPI / SPI présent, avec titre et description', pg.locator('#evm-diagram title').count() == 1 and 'CPI 1,16' in (pg.locator('#evm-diagram desc').text_content() or ''))
        # Recette Taux 1, étape 4 (7 décembre 2026) : le titre « SPI » chevauchait la graduation « 2,0 ».
        overlap = pg.evaluate("""() => {
          const texts = [...document.querySelectorAll('#evm-diagram text')];
          const spi = texts.find(x => x.textContent === 'SPI'), a = spi.getBoundingClientRect();
          return texts.filter(x => x !== spi).map(x => [x.textContent, x.getBoundingClientRect()])
            .filter(([, b]) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom).map(([s]) => s);
        }""")
        check('diagramme CPI / SPI : le titre « SPI » ne chevauche aucune graduation', overlap == [], overlap)
        pg.fill('#evm-label', 'Revue 1'); pg.click('#evm-add'); pg.wait_for_timeout(100)
        pts = sp(pg.inner_text('#evm-points'))
        check('R-88 : point de situation enregistré (date, libellé, indices)', '14 janv. 2026' in pts and 'Revue 1' in pts and '1,16' in pts, pts)
        axe_check(pg, 'onglet Budget avec valeur acquise et point de situation')
        pg.click('#evm-points button.danger'); pg.wait_for_timeout(100)
        check('R-88 : le point se supprime', pg.locator('#evm-points').count() == 0)
        esc()
        pg.click('#project-label')
        pg.fill('#p-evmgreen', '80'); pg.fill('#p-evmred', '90'); pg.locator('dialog[open] button:has-text("Enregistrer")').last.click(); pg.wait_for_timeout(100)
        check('R-82 : seuil rouge au-dessus du vert refusé', pg.locator('#p-evm-err').is_visible())
        pg.fill('#p-evmgreen', '120'); pg.fill('#p-evmred', '110'); pg.fill('#p-etc', '100'); axe_check(pg, 'fenêtre du projet avec seuils et ETC'); pg.locator('dialog[open] button:has-text("Enregistrer")').last.click(); pg.wait_for_timeout(100)
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget')
        evm = sp(pg.inner_text('#evm-tiles')); eac = sp(pg.inner_text('#evm-eac'))
        check('R-82 : avec le seuil vert à 120 %, CPI 1,16 devient à surveiller', 'à surveiller' in evm, evm)
        check('R-81 : ETC 100,00 → AC + ETC = 290,00 €', '290,00 €' in eac, eac)
        esc()

        # Défaut trouvé en recette (Budget 20 étape 3) : après export sans montants et réimport, les points restent lisibles.
        write('points-sans-montants.json', {'format': 3, 'name': 'Points seuls', 'projectStart': '2026-01-05',
              'tasks': [{'id': 'A', 'name': 'a', 'dur': 5}],
              'statusPoints': [{'date': '2026-01-09', 'label': 'Revue 1', 'cpi': 116, 'spi': 55}]})
        load('points-sans-montants.json')
        pg.click('button[data-click="openDashboard"]')
        check('R-88 : sans aucun montant mais avec un point de situation, l\'onglet Budget reste là', pg.locator('#dtab-budget').count() == 1)
        pg.click('#dtab-budget')
        pts = sp(pg.inner_text('#evm-points'))
        check('R-88 : le point réimporté montre CPI 1,16 et SPI 0,55 sans montant', 'Revue 1' in pts and '1,16' in pts and '0,55' in pts, pts)
        esc()
        load_fx('budget-sans-montant.json')
        pg.click('button[data-click="openDashboard"]')
        check('R-88 : sans montant ni point de situation, pas d\'onglet Budget (EF-117)', pg.locator('#dtab-budget').count() == 0)
        esc()

        # Parcours de la recette Budget 16 à 18, avec les projets d'essai fournis.
        def evm_text(sel='#evm-tiles'):
            pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget')
            return sp(pg.inner_text(sel))
        load_fx('valeur-acquise-passe.json')
        tl = evm_text()
        check('Budget 16 : PV 400,00, EV 220,00, AC 190,00, CV 30,00, SV −180,00, CPI 1,16, SPI 0,55', all(x in tl for x in ['400,00 €', '220,00 €', '190,00 €', '30,00 €', '−180,00 €', '1,16', '0,55']), tl)
        eac = sp(pg.inner_text('#evm-eac'))
        check('Budget 16 : EAC 345,45 / 290,00 / 370,00 et VAC 54,55 / 110,00 / 30,00', all(x in eac for x in ['345,45 €', '290,00 €', '370,00 €', '54,55 €', '110,00 €', '30,00 €']), eac)
        pg.click('dialog[open] button.dlg-mask'); pg.wait_for_timeout(100)
        tl = sp(pg.inner_text('#evm-tiles'))
        check('Budget 16 : montants masqués, CPI et SPI restent lisibles', '1,16' in tl and '0,55' in tl and '220,00' not in tl, tl)
        pg.click('dialog[open] button.dlg-mask'); pg.wait_for_timeout(100)
        esc()
        load_fx('valeur-acquise-futur.json')
        tl = evm_text()
        check('Budget 17 : SPI non calculable avec sa raison, CPI 0,50 en dérive', 'non calculable' in tl and 'aucun budget n\'est planifié' in tl and '0,50' in tl, tl)
        check('Budget 17 : le diagramme dit que la position n\'est pas calculable', 'non calculable' in (pg.locator('#evm-diagram desc').text_content() or ''))
        esc()
        load_fx('valeur-acquise-derive.json')
        tl = evm_text()
        check('Budget 18 : référence initiale BAC 400, EV 220, AC 210, CPI 1,05, SPI 0,55, 1 tâche ajoutée', all(x in tl for x in ['400,00 €', '220,00 €', '210,00 €', '1,05', '0,55']) and '1 tâche(s) ajoutée(s)' in sp(pg.inner_text('#evm-scope')), tl)
        esc()
        pg.click('button[data-click="openBaselines"]'); pg.check('#blr-B2'); pg.wait_for_timeout(100); esc()
        tl = evm_text()
        check('Budget 18 : référence replanifiée BAC 510, EV 244, CPI 1,16, SPI 0,48, plus de tâche ajoutée', all(x in tl for x in ['510,00 €', '244,00 €', '1,16', '0,48']) and pg.locator('#evm-scope').count() == 0, tl)
        esc()

        # ── Courbes PV / EV / AC dans le temps (EF-151, RG-59, R-101) ──────────────────────────────
        load_fx('valeur-acquise-courbes.json')
        txt = evm_text('#evc')
        check('EF-151 : section « Courbes PV / EV / AC » sous la valeur acquise, sur la baseline de référence',
              'Courbes PV / EV / AC' in txt and 'Baseline initiale' in sp(pg.inner_text('#evc-ref')) and pg.evaluate("!!document.querySelector('#evm ~ #evc')"), txt)
        legend = pg.evaluate("[...document.querySelectorAll('#evc .chart-legend li')].map(l => l.textContent)")
        check('EF-151 : légende par forme et texte', legend == ['PV, valeur planifiée (trait continu)', 'EV, valeur acquise (ronds aux mesures)', 'AC, coût réel (carrés aux mesures)'], legend)
        check('EF-151 : EV et AC marqués aux seules mesures (point du 09/01, aujourd\'hui)', pg.locator('#evc circle.mark.ev').count() == 2 and pg.locator('#evc rect.mark.ac').count() == 2)
        check('EF-151 : titre et description propres à la courbe, aucun identifiant en double dans l\'onglet',
              pg.get_attribute('#evc svg.scurve', 'aria-labelledby') == 'evc-title evc-desc' and pg.evaluate("(() => { const ids = [...document.querySelectorAll('#dash-win [id]')].map(e => e.id); return ids.length === new Set(ids).size; })()"))
        check('RG-59 : le point relu sans montants est signalé, non tracé', '1 (sans montants' in sp(pg.inner_text('#evc-skipped')), pg.inner_text('#evc-skipped') if pg.locator('#evc-skipped').count() else '')
        check('RG-59 : l\'aide explique que l\'AC n\'est pas celui de la courbe des coûts', 'tâches terminées' in txt)
        pg.click('[data-click="dashEvcValues"]'); pg.wait_for_timeout(100)
        rows = pg.evaluate("[...document.querySelectorAll('#evc-values tbody tr')].map(r => r.textContent)")
        check('R-101 : tableau par semaine — 100,00 / 80,00 / 140,00 au point du 09/01, 200,00 / 140,00 / 150,00 aujourd\'hui',
              len(rows) == 2 and all(x in sp(rows[0]) for x in ['100,00 €', '80,00 €', '140,00 €', 'Revue etude']) and all(x in sp(rows[1]) for x in ['200,00 €', '140,00 €', '150,00 €', 'Aujourd\'hui']), rows)
        check('EF-151 : le bouton « Afficher les valeurs » garde le focus et dit son état', pg.evaluate("document.activeElement.dataset.click") == 'dashEvcValues' and pg.get_attribute('[data-click="dashEvcValues"]', 'aria-expanded') == 'true')
        axe_check(pg, 'onglet Budget avec les courbes PV / EV / AC et leurs valeurs')
        pg.click('#evc-month'); pg.wait_for_timeout(100)
        rows = pg.evaluate("[...document.querySelectorAll('#evc-values tbody tr')].map(r => r.textContent)")
        check('R-101 : par mois, une période où la mesure du jour l\'emporte, focus sur le choix', len(rows) == 1 and '150,00 €' in sp(rows[0]) and pg.evaluate("document.activeElement.id") == 'evc-month', rows)
        pg.click('#evc-week'); pg.wait_for_timeout(100)
        pg.click('dialog[open] button.dlg-mask'); pg.wait_for_timeout(100)
        vals = sp(pg.inner_text('#evc-values'))
        check('EF-125 : montants des courbes masqués (tableau, axe, étiquettes)', '200,00' not in vals and '••••' in vals and '200,00' not in sp(pg.locator('#evc svg').text_content()), vals)
        pg.click('dialog[open] button.dlg-mask'); pg.wait_for_timeout(100)
        pg.click('[data-click="dashEvcValues"]'); pg.wait_for_timeout(100)
        esc()
        load_fx('valeur-acquise-passe.json')
        txt = evm_text('#evc')
        check('B2 : sans baseline de référence, la section dit pourquoi aucune courbe ne s\'affiche', 'Aucune courbe' in txt and 'Capturez une baseline' in txt and pg.locator('#evc svg').count() == 0, txt)
        esc()

        # X2 : bloc « Valeur acquise » du rapport d'état pour un projet qui n'a plus que des points de situation.
        load('points-sans-montants.json')
        pg.click('button[data-click="openReport"]'); pg.wait_for_selector('#report-preview')
        rep = sp(pg.inner_text('#report-preview'))
        check('X2 : sans montant, le rapport garde le bloc Valeur acquise avec les CPI et SPI des points', 'Valeur acquise' in rep and 'Revue 1 : CPI 1,16, SPI 0,55' in rep, rep)
        check('X2 : l\'indice du jour reste « non calculable » avec sa raison, jamais 0', 'CPI, indice de coût : non calculable (aucun budget de tâche saisi)' in rep, rep)
        esc()
        load_fx('budget-sans-montant.json')
        pg.click('button[data-click="openReport"]'); pg.wait_for_selector('#report-preview')
        check('X2 : sans montant ni point de situation, pas de bloc Valeur acquise', 'Valeur acquise' not in pg.inner_text('#report-preview'))
        esc()

        # ── Colonnes de la liste (EF-143 à EF-146, RG-52, RG-53, R-89 à R-91) ─────────────────────
        heads_js = "[...document.querySelectorAll('#tasks-table thead th')].map(t => t.textContent.trim())"
        load_fx('colonnes-personnalisees.json')
        check('R-89 : le projet ouvert garde ses colonnes et leur ordre (Budget affiché sans montant)', pg.evaluate(heads_js) == ['Activité', 'N°', 'Début', 'Fin', 'Statut', 'Budget'], pg.evaluate(heads_js))
        check('R-89 : chaque ligne a autant de cellules que de colonnes', pg.evaluate("[...document.querySelectorAll('#task-rows tr')].every(tr => tr.querySelectorAll('td').length === 6 || tr.classList.contains('group-row'))"))
        open_disc(pg, '#btn-cols-menu'); pg.click('#btn-columns'); pg.wait_for_timeout(100)
        check('RG-52 : identifiant et nom sont obligatoires (cases désactivées)', pg.is_disabled('#col-show-id') and pg.is_disabled('#col-show-name') and pg.is_enabled('#col-show-dur'))
        check('RG-53 : les cases cochées sont celles du projet, dans l\'ordre', pg.evaluate("[...document.querySelectorAll('#cols-table tbody tr')].slice(0, 6).map(r => r.querySelector('label').textContent.trim())") == ['Activité', 'N°', 'Début', 'Fin', 'Statut', 'Budget'])
        check('RG-53 : la première colonne n\'a pas de bouton Monter, la dernière affichée pas de bouton Descendre', pg.is_disabled('#col-up-name') and pg.is_disabled('#col-down-budget') and pg.is_disabled('#col-down-actual'))
        axe_check(pg, 'fenêtre des colonnes')
        pg.check('#col-show-dur'); pg.wait_for_timeout(100)
        check('R-91 : afficher Durée la place à son rang d\'origine (après N°)', pg.evaluate(heads_js) == ['Activité', 'N°', 'Durée', 'Début', 'Fin', 'Statut', 'Budget'], pg.evaluate(heads_js))
        check('R-91 : le focus reste sur la case', pg.evaluate("document.activeElement.id") == 'col-show-dur')
        pg.uncheck('#col-show-status'); pg.wait_for_timeout(100)
        check('R-91 : masquer Statut', 'Statut' not in pg.evaluate(heads_js))
        pg.click('#col-up-end'); pg.wait_for_timeout(100)
        check('R-91 : Monter Fin la place avant Début, le focus reste sur le bouton', pg.evaluate(heads_js) == ['Activité', 'N°', 'Durée', 'Fin', 'Début', 'Budget'] and pg.evaluate("document.activeElement.id") == 'col-up-end', pg.evaluate(heads_js))
        check('R-91 : le déplacement est annoncé', 'Fin : position' in sp(pg.inner_text('body')))
        pg.click('#col-down-name'); pg.wait_for_timeout(100)
        check('R-91 : Descendre Activité la place après N°', pg.evaluate(heads_js)[:2] == ['N°', 'Activité'], pg.evaluate(heads_js))
        axe_check(pg, 'fenêtre des colonnes après modifications')
        esc()
        check('EF-143 : le choix est une modification du projet (annulable)', not pg.is_disabled('#btn-undo'))
        open_disc(pg, '#btn-cols-menu'); pg.select_option('#freeze-cols', '2'); pg.wait_for_timeout(100)
        check('EF-146 : « Figer » garde les deux premières colonnes affichées, quelles qu\'elles soient', pg.evaluate("document.querySelectorAll('#tasks-table thead th')[1].getBoundingClientRect().width > 0") and pg.evaluate("getComputedStyle(document.querySelectorAll('#tasks-table thead th')[1]).position") == 'sticky')
        open_disc(pg, '#btn-cols-menu'); pg.select_option('#freeze-cols', '0')
        pg.click('#btn-undo'); pg.wait_for_timeout(100)
        check('EF-143 : Annuler annule le dernier changement de colonnes', pg.evaluate(heads_js) != ['N°', 'Activité', 'Durée', 'Fin', 'Début', 'Budget'])
        open_disc(pg, '#btn-cols-menu'); pg.click('#btn-columns'); pg.wait_for_timeout(100)
        pg.click('#col-reset'); pg.wait_for_timeout(100)
        check('RG-52 : l\'ordre d\'origine rétabli n\'affiche Budget et Coût réel que s\'il y a un montant (ici aucun)', pg.evaluate(heads_js) == ['N°', 'Activité', 'Durée', 'Début', 'Fin', 'Début réel', 'Fin réel', 'Dépendances', 'Ressource', 'Statut'], pg.evaluate(heads_js))
        esc()
        # Défaut signalé en recette (Colonnes 1) : après un réglage de largeur à la main, une colonne affichée ensuite
        # doit recevoir une largeur bornée, jamais l'espace restant de la table.
        pg.set_viewport_size({'width': 1909, 'height': 900})
        load_fx('colonnes-personnalisees.json')
        sep_box = pg.locator('#tasks-table .col-resize[data-col="start"]').bounding_box()
        pg.mouse.move(sep_box['x'] + 3, sep_box['y'] + 5); pg.mouse.down(); pg.mouse.move(sep_box['x'] + 43, sep_box['y'] + 5, steps=4); pg.mouse.up(); pg.wait_for_timeout(100)
        open_disc(pg, '#btn-cols-menu'); pg.click('#btn-columns'); pg.wait_for_timeout(100); pg.check('#col-show-dur'); pg.check('#col-show-rstart'); pg.check('#col-show-deps'); esc()
        widths = pg.evaluate("[...document.querySelectorAll('#tasks-table col')].map(c => [c.dataset.col, parseInt(c.style.width) || 0])")
        check('Colonnes : après un réglage manuel, toute colonne affichée a une largeur fixée', all(w > 0 for _, w in widths) and len(widths) == 9, widths)
        ths = pg.evaluate("[...document.querySelectorAll('#tasks-table thead th')].map(t => [t.dataset.col, Math.round(t.getBoundingClientRect().width)])")
        check('Colonnes : aucune colonne ne dépasse sa limite, la table vaut la somme des colonnes', all(w <= {'name': 1000}.get(k, 800) for k, w in ths) and abs(pg.evaluate("Math.round(document.getElementById('tasks-table').getBoundingClientRect().width)") - sum(w for _, w in ths)) <= 2, ths)
        open_disc(pg, '#btn-cols-menu'); pg.click('button:has-text("Largeurs par défaut")')
        pg.set_viewport_size({'width': 1500, 'height': 950})

        # Export puis réimport : le choix voyage avec le fichier.
        load_fx('colonnes-personnalisees.json')
        open_disc(pg, '#btn-cols-menu'); pg.click('#btn-columns'); pg.wait_for_timeout(100)
        pg.uncheck('#col-show-budget'); pg.wait_for_timeout(100); esc()
        check('EF-144 : masquer Budget laisse la liste choisie (la persistance est vérifiée par R-90)', pg.evaluate(heads_js) == ['Activité', 'N°', 'Début', 'Fin', 'Statut'], pg.evaluate(heads_js))

        # ── Étape C : taux des ressources (EF-147 à EF-150, RG-54 à RG-58, R-92 à R-99) ───────────────
        mask_off = lambda: pg.get_attribute('#btn-mask', 'aria-pressed') != 'true' or pg.click('#btn-mask')
        mask_off()
        load('budget.json')
        pg.click('button[data-click="openResources"]'); pg.wait_for_timeout(100)
        heads = pg.evaluate("[...document.querySelectorAll('#res-win thead th')].map(t => t.textContent)")
        check('EF-147 : sans profil ni taux, la fenêtre Ressources garde ses colonnes d\'avant', 'Profil de coût' not in heads and 'Taux par jour' not in heads, heads)
        check('EF-147 : le bouton « Profils de coût… » est toujours là', pg.locator('#btn-profiles').count() == 1)
        pg.click('button[data-click="openResourceSheet"]'); pg.wait_for_timeout(100)
        check('EF-147 : la fiche ressource n\'a pas de rubrique de coût sans profil ni taux', pg.locator('#rs-cost').count() == 0)
        esc()
        # Recette Taux 1, étape 3 (7 décembre 2026) : une ressource sans tâche affichait « null » sous la charge totale.
        pg.click('#res-win button[data-click="resAdd"]'); pg.wait_for_timeout(100)
        pg.click('#res-win tbody tr:last-child button[data-click="openResourceSheet"]'); pg.wait_for_timeout(100)
        sheet = pg.locator('dialog[open]').last.inner_text()
        check('fiche d\'une ressource sans tâche : « 0 tâche », sans texte « null »', '0 tâche' in sheet and 'null' not in sheet, sheet[-120:])
        esc(); esc()

        load_fx('taux-profils-base.json')
        pg.click('button[data-click="openResources"]'); pg.wait_for_timeout(100)
        heads = pg.evaluate("[...document.querySelectorAll('#res-win thead th')].map(t => t.textContent)")
        res_txt = sp(pg.inner_text('#res-win'))
        check('EF-147 : avec des profils, colonnes « Profil de coût » et « Taux par jour »', 'Profil de coût' in heads and 'Taux par jour' in heads, heads)
        check('R-92 : taux du jour affichés, 400,00 € pour Alice et 450,00 € pour Bob, avec leur origine « profil »', '400,00 €' in res_txt and '450,00 €' in res_txt and res_txt.count('(profil)') == 2, res_txt)
        check('les listes déroulantes de profil portent le profil de chaque ressource',
              pg.evaluate("[...document.querySelectorAll('#res-win select[data-change=resProfile]')].map(s => s.selectedOptions[0].textContent)") == ['Analyste', 'Développeur'])
        axe_check(pg, 'fenêtre Ressources avec profils et taux')

        # Fenêtre des profils : ajouter, renommer, lignes de taux, doublon refusé, supprimer.
        pg.click('#btn-profiles'); pg.wait_for_timeout(120)
        check('EF-147 : la fenêtre des profils liste les deux profils', pg.locator('#prof-win .prof-card').count() == 2)
        check('RGAA 9.1 : chaque carte de profil a son titre h3 (sous le h2 de la fenêtre), qui nomme la section',
              pg.evaluate("""[...document.querySelectorAll('#prof-win .prof-card')].map(s => {
                const hd = document.getElementById(s.getAttribute('aria-labelledby'));
                return hd && hd.tagName === 'H3' && s.firstElementChild === hd ? hd.textContent : null; })""") == ['Analyste', 'Développeur']
              and pg.evaluate("document.querySelector('dialog[open] .dialog-head h2') !== null"))
        check('RG-58 : aide sous le nom du profil, « Intitulé de fonction (ex. Chef de projet), jamais le nom d\'une personne », liée au champ',
              sp(pg.inner_text('#prof-hint-P1')) == "Intitulé de fonction (ex. Chef de projet), jamais le nom d'une personne"
              and 'prof-hint-P1' in pg.get_attribute('#prof-name-P1', 'aria-describedby').split())
        axe_check(pg, 'fenêtre des profils de coût')
        pg.click('#prof-add'); pg.wait_for_timeout(100)
        check('EF-147 : un profil ajouté a le focus sur son nom', pg.evaluate("document.activeElement.id") == 'prof-name-P3')
        pg.fill('#prof-name-P3', 'Chef de projet'); pg.press('#prof-name-P3', 'Tab'); pg.wait_for_timeout(100)
        check('EF-147 : renommer un profil', pg.input_value('#prof-name-P3') == 'Chef de projet' and sp(pg.inner_text('#prof-h-P3')) == 'Chef de projet')
        pg.fill('#prof-name-P3', 'analyste'); pg.press('#prof-name-P3', 'Tab'); pg.wait_for_timeout(100)
        check('EF-147 : un nom de profil déjà pris (casse ignorée) est refusé, message près du champ', not pg.locator('#perr-P3').is_hidden() and pg.get_attribute('#prof-name-P3', 'aria-invalid') == 'true')
        check('RGAA 11.10 : le message d\'erreur du nom de profil est restitué (role="alert")', pg.get_attribute('#perr-P3', 'role') == 'alert')
        pg.fill('#prof-name-P3', 'Chef de projet'); pg.press('#prof-name-P3', 'Tab'); pg.wait_for_timeout(100)
        pg.click('#rl-pP3-add'); pg.wait_for_timeout(100)
        check('EF-148 : première ligne « Depuis le début », focus sur son taux', 'Depuis le début' in sp(pg.inner_text('#rl-pP3')) and pg.evaluate("document.activeElement.id") == 'rl-pP3-rate-0')
        check('RGAA 11.2 : le taux a une étiquette visible « Taux par jour (€) », reliée par for, contenue dans son nom accessible',
              sp(pg.inner_text('label[for="rl-pP3-rate-0"]')) == 'Taux par jour (€)'
              and pg.get_attribute('#rl-pP3-rate-0', 'aria-label').startswith('Taux par jour (€) ('), pg.get_attribute('#rl-pP3-rate-0', 'aria-label'))
        pg.fill('#rl-pP3-rate-0', '600'); pg.press('#rl-pP3-rate-0', 'Tab'); pg.wait_for_timeout(100)
        check('EF-148 : « 600 » est gardé et relu tel quel (60 000 centimes)', pg.input_value('#rl-pP3-rate-0') == '600' and pg.locator('#rl-err-pP3').is_hidden())
        pg.fill('#rl-pP3-rate-0', '12abc'); pg.press('#rl-pP3-rate-0', 'Tab'); pg.wait_for_timeout(100)
        check('EF-148 : un taux illisible est refusé et dit pourquoi', 'montant' in pg.inner_text('#rl-err-pP3') and pg.get_attribute('#rl-pP3-rate-0', 'aria-invalid') == 'true', pg.inner_text('#rl-err-pP3'))
        pg.fill('#rl-pP3-rate-0', '600'); pg.press('#rl-pP3-rate-0', 'Tab'); pg.wait_for_timeout(100)
        pg.fill('#rl-pP3-rate-0', '2000000'); pg.press('#rl-pP3-rate-0', 'Tab'); pg.wait_for_timeout(100)
        check('RG-54 : un taux au-dessus de 1 000 000,00 par jour est refusé', not pg.locator('#rl-err-pP3').is_hidden() and '1 000 000,00' in sp(pg.inner_text('#rl-err-pP3')), pg.inner_text('#rl-err-pP3'))
        pg.fill('#rl-pP3-rate-0', '600'); pg.press('#rl-pP3-rate-0', 'Tab'); pg.wait_for_timeout(100)
        pg.click('#rl-pP3-add'); pg.wait_for_timeout(100)
        check('EF-148 : une deuxième ligne démarre un jour libre (14/01/2026) au dernier taux', pg.evaluate("[...document.querySelectorAll('#rl-pP3 input[type=date]')].map(i => i.value)") == ['2026-01-14'] and pg.input_value('#rl-pP3-rate-1') == '600')
        pg.click('#rl-pP3-add'); pg.wait_for_timeout(100)
        check('EF-148 : une troisième ligne prend le jour libre suivant', pg.evaluate("[...document.querySelectorAll('#rl-pP3 input[type=date]')].map(i => i.value)") == ['2026-01-14', '2026-01-15'])
        pg.fill('#rl-pP3-from-2', '2026-01-14'); pg.press('#rl-pP3-from-2', 'Tab'); pg.wait_for_timeout(100)
        check('RG-54 : deux lignes le même jour sont refusées, rien n\'est modifié', pg.evaluate("[...document.querySelectorAll('#rl-pP3 input[type=date]')].map(i => i.value)") == ['2026-01-14', '2026-01-14'] and 'même jour' in pg.inner_text('#rl-err-pP3') and pg.get_attribute('#rl-pP3-from-2', 'aria-invalid') == 'true')
        pg.fill('#rl-pP3-from-2', '2026-01-10'); pg.press('#rl-pP3-from-2', 'Tab'); pg.wait_for_timeout(100)
        check('RG-54 : les lignes restent triées par date après une modification', pg.evaluate("[...document.querySelectorAll('#rl-pP3 input[type=date]')].map(i => i.value)") == ['2026-01-10', '2026-01-14'])
        axe_check(pg, 'fenêtre des profils avec lignes de taux et erreur')
        pg.click('#rl-pP3 button.icon >> nth=0'); pg.wait_for_timeout(100)
        check('EF-148 : supprimer une ligne de taux', pg.locator('#rl-pP3 li').count() == 2)
        check('annulable comme une modification', not pg.is_disabled('#btn-undo'))
        pg.click('#prof-win button:has-text("Supprimer le profil Chef de projet")'); pg.wait_for_timeout(100)
        check('EF-147 : la confirmation nomme le profil et « Annuler » a le focus', 'Chef de projet' in sp(pg.locator('dialog[open]').last.inner_text()) and pg.evaluate("document.activeElement.textContent.trim()") == 'Annuler')
        pg.locator('dialog[open]').last.locator('button:has-text("Supprimer")').click(); pg.wait_for_timeout(120)
        check('EF-147 : profil supprimé après confirmation, le focus passe sur « Ajouter un profil »', pg.locator('#prof-win .prof-card').count() == 2 and 'Chef de projet' not in pg.eval_on_selector_all('#prof-win .prof-card h3', 'els => els.map(e => e.textContent)') and pg.evaluate("document.activeElement.id") == 'prof-add')
        # Un profil utilisé : la confirmation dit combien de ressources le perdent, et Annuler rend tout d'un coup.
        pg.click('#prof-win button:has-text("Supprimer le profil Analyste")'); pg.wait_for_timeout(100)
        check('EF-147 : la confirmation dit qu\'une ressource perdra son profil', '1 ressource perdra son profil' in sp(pg.locator('dialog[open]').last.inner_text()), sp(pg.locator('dialog[open]').last.inner_text()))
        pg.locator('dialog[open]').last.locator('button:has-text("Supprimer")').click(); pg.wait_for_timeout(120)
        check('EF-147 : après suppression, Alice n\'a plus de profil', pg.locator('#prof-win .prof-card').count() == 1)
        pg.wait_for_timeout(150)  # le focus est replacé après le rendu suivant (focusSettled)
        check('EF-147 : après la suppression d\'un profil utilisé, le focus est sur « Ajouter un profil », pas sur le profil restant', pg.evaluate("document.activeElement.id") == 'prof-add')
        esc()
        check('EF-147 : la fenêtre Ressources montre Alice « sans taux »', 'sans taux' in sp(pg.inner_text('#res-win')))
        esc()
        pg.click('#btn-undo'); pg.wait_for_timeout(120)
        pg.click('button[data-click="openResources"]'); pg.wait_for_timeout(100)
        check('EF-147 : Annuler rend le profil et le lien d\'Alice en un seul pas', pg.input_value('#res-win select[data-change=resProfile] >> nth=0') == 'P1' and '400,00 €' in sp(pg.inner_text('#res-win')))
        pg.click('#btn-profiles'); pg.wait_for_timeout(100)
        esc()
        check('EF-147 : à la fermeture de la fenêtre des profils, le focus revient sur « Profils de coût… »', pg.evaluate("document.activeElement.id") == 'btn-profiles')
        # Un profil supprimé libère ses ressources : elles ne sont plus valorisées (signalé).
        pg.select_option('#res-win select[data-change=resProfile] >> nth=0', ''); pg.wait_for_timeout(100)
        check('EF-147 : « Aucun profil » retire le profil d\'une ressource, le focus reste sur la liste', pg.input_value('#res-win select[data-change=resProfile] >> nth=0') == '' and 'sans taux' in sp(pg.inner_text('#res-win')) and pg.evaluate("document.activeElement.dataset.change") == 'resProfile')
        pg.select_option('#res-win select[data-change=resProfile] >> nth=0', 'P1'); pg.wait_for_timeout(100)
        check('retour au profil Analyste', pg.input_value('#res-win select[data-change=resProfile] >> nth=0') == 'P1' and '400,00 €' in sp(pg.inner_text('#res-win')))
        # Recette Taux 4, étape 6 (7 décembre 2026) : annuler depuis une fenêtre, sans la fermer. Le focus est sur la liste.
        pg.keyboard.press('Control+z'); pg.wait_for_timeout(120)
        check('Ctrl + Z dans la fenêtre Ressources : le profil d\'Alice est retiré, la fenêtre reste ouverte et redessinée',
              pg.locator('#res-win').count() == 1 and pg.input_value('#res-win select[data-change=resProfile] >> nth=0') == '' and 'sans taux' in sp(pg.inner_text('#res-win')))
        check('après Ctrl + Z, le focus reste sur la même liste', pg.evaluate("document.activeElement.dataset.change") == 'resProfile' and pg.evaluate("document.activeElement.dataset.arg") == 'R1')
        check('l\'annulation est annoncée dans la fenêtre (la région de la page est inerte)', 'annul' in pg.evaluate("[...document.querySelectorAll('dialog[open]')].pop().querySelector('.dlg-live').textContent").lower())
        pg.keyboard.press('Control+y'); pg.wait_for_timeout(120)
        check('Ctrl + Y dans la fenêtre rétablit le profil Analyste', pg.input_value('#res-win select[data-change=resProfile] >> nth=0') == 'P1' and '400,00 €' in sp(pg.inner_text('#res-win')))
        # Une confirmation ouverte au-dessus (fenêtre non vivante) bloque l'annulation : rien ne change sous elle.
        pg.click('#res-win button[data-click="resDelete"] >> nth=0'); pg.wait_for_timeout(100)
        pg.keyboard.press('Control+z'); pg.wait_for_timeout(120)
        esc()
        check('une confirmation ouverte bloque Ctrl + Z : Alice garde le profil Analyste', pg.input_value('#res-win select[data-change=resProfile] >> nth=0') == 'P1')
        # Recette Taux 2, étape 1 (7 décembre 2026) : avec les colonnes de taux, la fenêtre défilait en largeur et la croix
        # partait avec le contenu. La fenêtre s'élargit selon son contenu ; elle ne défile jamais en largeur ; la croix reste visible.
        for vw in (1500, 1000):
            pg.set_viewport_size({'width': vw, 'height': 900}); pg.wait_for_timeout(100)
            geo = pg.evaluate("""() => { const d = [...document.querySelectorAll('dialog[open]')].pop(), x = d.querySelector('.dlg-x').getBoundingClientRect(), r = d.getBoundingClientRect();
              return { over: d.scrollWidth - d.clientWidth, xIn: x.right <= r.right && x.left >= r.left, fits: d.querySelector('table').getBoundingClientRect().width <= d.querySelector('.dialog-body').clientWidth + 1 }; }""")
            ok = geo['over'] <= 1 and geo['xIn'] and (vw < 1100 or geo['fits'])
            check(f'fenêtre Ressources à {vw} px : pas de défilement de toute la fenêtre en largeur, croix visible' + (', tableau entier' if vw >= 1100 else ''), ok, geo)
        # Croix fixe en haut à droite quel que soit l'axe de défilement : seul le corps défile, jamais la fenêtre.
        pg.set_viewport_size({'width': 800, 'height': 360}); pg.wait_for_timeout(100)
        geo = pg.evaluate("""() => { const d = [...document.querySelectorAll('dialog[open]')].pop(), b = d.querySelector('.dialog-body'), x = () => d.querySelector('.dlg-x').getBoundingClientRect();
          const before = x(); b.scrollTop = 9999; b.scrollLeft = 9999; const after = x(), r = d.getBoundingClientRect();
          return { scrolls: b.scrollTop > 0 && b.scrollLeft > 0, dlgScroll: d.scrollHeight - d.clientHeight + d.scrollWidth - d.clientWidth,
                   same: Math.abs(before.top - after.top) < 1 && Math.abs(before.left - after.left) < 1, xIn: after.right <= r.right && after.top >= r.top }; }""")
        check('écran 800 × 360 : le corps défile dans les deux sens, la fenêtre jamais, et la croix ne bouge pas (en haut à droite)',
              geo['scrolls'] and geo['dlgScroll'] <= 1 and geo['same'] and geo['xIn'], geo)
        # Écran très bas (fort zoom) : toute la fenêtre défile, le corps garde sa hauteur (contenu atteignable).
        pg.set_viewport_size({'width': 800, 'height': 280}); pg.wait_for_timeout(100)
        low = pg.evaluate("(() => { const d = [...document.querySelectorAll('dialog[open]')].pop(); return { dlg: d.scrollHeight - d.clientHeight, body: d.querySelector('.dialog-body').clientHeight }; })()")
        check("écran 800 × 280 : toute la fenêtre défile et le corps n'est pas écrasé", low['dlg'] > 0 and low['body'] > 150, low)
        pg.set_viewport_size({'width': 1500, 'height': 950})

        # Fiche d'une ressource : taux nominatif, jours-personne et coût.
        pg.click('#res-win button[data-click="openResourceSheet"] >> nth=0'); pg.wait_for_timeout(120)
        sheet = sp(pg.inner_text('#rs-win'))
        check('RG-55 : fiche d\'Alice, charge totale 10 jours-personne, coût 4 000,00 € (T1 : 5 j-p, T3 : 5 j-p à 400,00 €)', 'Charge totale : 10 jours-personne' in sheet and 'Coût prévu : 4 000,00 €' in sheet and sheet.count('5 j-p') == 2, sheet)
        check('la charge n\'est écrite qu\'une fois dans la fiche (pas de « 10 j-p » en double)', '10 j-p' not in sp(pg.inner_text('#rs-cost')))
        pg.select_option('#rs-profile', ''); pg.wait_for_timeout(100)
        check('EF-147 : changer le profil dans la fiche garde le focus sur cette liste, dans la fiche', pg.evaluate("document.activeElement.id") == 'rs-profile' and 'sans taux' in sp(pg.inner_text('#rs-win')))
        pg.select_option('#rs-profile', 'P1'); pg.wait_for_timeout(100)
        check('retour au profil Analyste dans la fiche', '4 000,00 €' in sp(pg.inner_text('#rs-win')))
        axe_check(pg, 'fiche ressource avec rubrique de coût')
        pg.click('#rl-rR1-add'); pg.wait_for_timeout(100)
        pg.fill('#rl-rR1-rate-0', '650'); pg.press('#rl-rR1-rate-0', 'Tab'); pg.wait_for_timeout(100)
        sheet = sp(pg.inner_text('#rs-win'))
        check('RG-54 : le taux nominatif (650,00 €) remplace celui du profil : 10 j-p = 6 500,00 €', '6 500,00 €' in sheet and pg.input_value('#rl-rR1-rate-0') == '650', sheet)
        pg.click('#rs-win button:has-text("Supprimer le taux nominatif")'); pg.wait_for_timeout(100)
        check('retour au taux du profil après suppression du taux nominatif', '4 000,00 €' in sp(pg.inner_text('#rs-win')) and pg.locator('#rl-rR1 li').count() == 0)
        esc(); esc()

        # Fiche de tâche.
        open_task('T1')
        hint = sp(pg.inner_text('#assign-cost'))
        check('RG-55 : fiche de T1, « 5 j-p · 2 000,00 € » selon le planning enregistré', '5 j-p' in hint and '2 000,00 €' in hint, hint)
        axe_check(pg, 'fiche de tâche avec le coût des ressources')
        esc()

        # Onglet Budget : coût des ressources comparé au budget saisi (option 1 : le budget saisi reste la référence).
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget'); pg.wait_for_timeout(120)
        tiles = sp(pg.inner_text('#bud-rates-tiles'))
        check('RG-56 : BAC saisi 14 500,00 €, coût des ressources 13 000,00 €, écart 1 500,00 €', all(x in tiles for x in ['14 500,00 €', '13 000,00 €', '1 500,00 €']), tiles)
        table = sp(pg.inner_text('#bud-rates-table'))
        check('RG-56 : Alice 10 j-p 4 000,00 € (estimé 2 000,00 €), Bob 20 j-p 9 000,00 € (estimé 4 500,00 €)', all(x in table for x in ['10 j-p', '20 j-p', '4 000,00 €', '9 000,00 €', '2 000,00 €', '4 500,00 €']), table)
        check('RG-56 : total en pied, 30 j-p, 13 000,00 € et 6 500,00 € estimés', '30 j-p' in table.split('Total')[-1] and '6 500,00 €' in table.split('Total')[-1], table)
        check('RG-57 : aucun total partiel quand chaque affectation a un taux', pg.locator('#bud-rates-partial').count() == 0)
        evm = sp(pg.inner_text('#evm-tiles'))
        check('R-97 : l\'EVM ne bouge pas : EV 7 500,00 € (2 500 + 50 % de 10 000), AC 5 400,00 €', '7 500,00 €' in evm and '5 400,00 €' in evm, evm)
        axe_check(pg, 'onglet Budget avec le coût des ressources')
        esc()

        # Masquage : un taux est un montant (RG-41).
        pg.click('#btn-mask'); pg.wait_for_timeout(100)
        pg.click('button[data-click="openResources"]'); pg.wait_for_timeout(100)
        check('RG-41 : taux masqués dans la fenêtre Ressources', '400,00' not in sp(pg.inner_text('#res-win')) and '••••' in pg.inner_text('#res-win'))
        pg.click('#btn-profiles'); pg.wait_for_timeout(100)
        check('RG-41 : lignes de taux non modifiables et expliquées quand les montants sont masqués', pg.locator('#prof-win input[id^="rl-"]:not([disabled])').count() == 0 and 'masqués' in pg.inner_text('#prof-win'))
        r = masked_field('#rl-pP1-rate-0', 'Taux par jour (€)')
        check('EF-125 : un taux masqué est un texte « •••• » lu « montant masqué », étiquette « Taux par jour (€) » conservée', r == 'ok', r)
        axe_check(pg, 'fenêtre des profils, montants masqués')
        esc(); esc()
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget'); pg.wait_for_timeout(100)
        check('RG-41 : coût des ressources masqué dans l\'onglet Budget', '13 000' not in sp(pg.inner_text('#bud-rates')) and '30 j-p' in sp(pg.inner_text('#bud-rates')))
        esc()
        pg.click('#btn-mask'); pg.wait_for_timeout(100)

        # Fichiers : « Inclure les montants » et export anonymisé (RG-58).
        load_fx('taux-historique.json')

        def export_c(amounts, anon=False):
            open_disc(pg, '#btn-file'); pg.click('button[data-click="exportFile"]'); pg.check('#exp-f-json')
            if amounts:
                pg.check('#exp-amounts')
            if anon:
                pg.check('#exp-anon')
            with pg.expect_download() as dl:
                pg.locator('dialog[open]').last.locator('button:has-text("Exporter")').first.click()
            return Path(dl.value.path()).read_text(encoding='utf-8')

        j_bare = export_c(False)
        jb = json.loads(j_bare)
        check('RG-58 : sans montants, aucun taux dans le fichier (le profil garde son nom, ses lignes sont vides)',
              '"rate"' not in j_bare and jb['profiles'] == [{'id': 'P1', 'name': 'Analyste', 'rates': []}] and all('rates' not in r for r in jb['resources']), json.dumps(jb['profiles']))
        j_full = json.loads(export_c(True))
        check('RG-58 : avec montants, lignes de taux écrites en centimes (profil et prestataire)',
              j_full['profiles'][0]['rates'] == [{'from': '', 'rate': 40000}, {'from': '2026-01-08', 'rate': 42000}]
              and j_full['resources'][1]['rates'] == [{'from': '', 'rate': 70000}] and j_full['resources'][0]['profile'] == 'Analyste', json.dumps(j_full['profiles']))
        j_anon = export_c(True, anon=True)
        check('RG-58 : fichier anonymisé avec montants : plus de taux nominatif, le taux du profil reste, aucun nom', '70000' not in j_anon and '40000' in j_anon and 'Dave' not in j_anon and 'Alice' not in j_anon, j_anon[:500])
        ja = json.loads(j_anon)
        check('RG-58 (3 novembre 2026) : anonymisé, le profil devient « Profil 1 », lien de la ressource conservé, intitulé d\'origine absent',
              ja['profiles'][0]['name'] == 'Profil 1' and ja['resources'][0]['profile'] == 'Profil 1' and 'Analyste' not in j_anon, json.dumps(ja['profiles']))

        # Révision de taux, taux nominatif d'un prestataire, ressource sans taux.
        load_fx('taux-historique.json')
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget'); pg.wait_for_timeout(120)
        t2 = sp(pg.inner_text('#bud-rates'))
        check('R-93 : Alice 5 j du lundi au vendredi, 3 j à 400,00 € puis 2 j à 420,00 € = 2 040,00 €', '2 040,00 €' in t2, t2)
        check('R-96 : le prestataire a son taux nominatif, 2 j à 700,00 € = 1 400,00 € ; total 3 440,00 €', '1 400,00 €' in t2 and '3 440,00 €' in t2 and '(nominatif)' in t2, t2)
        esc()
        load_fx('taux-sans-taux.json')
        pg.click('button[data-click="openDashboard"]'); pg.click('#dtab-budget'); pg.wait_for_timeout(120)
        t3 = sp(pg.inner_text('#bud-rates'))
        check('R-95 : deux affectations sans taux, total partiel annoncé (Bob : profil sans taux ; Camille : aucun profil)', '2 affectations' in t3 and 'Total partiel' in t3 and '2 000,00 €' in t3, t3)
        check('R-95 : une ressource sans taux est dite « sans taux », jamais valorisée à 0 en silence', t3.count('sans taux') >= 2, t3)
        # Recette Taux 8, étape 7 (7 décembre 2026) : le montant d'une ressource partiellement valorisée est marqué sur sa ligne.
        marks = pg.evaluate("Object.fromEntries([...document.querySelectorAll('#bud-rates-table tbody tr, #bud-rates-table tfoot tr')].map(r => [r.querySelector('th').textContent, r.cells[4].textContent]))")
        check('RG-57 : le coût de Bob et de Camille porte « (sans taux) », le total « (partiel) », celui de Alice (complète) : rien',
              '(sans taux)' in marks.get('Bob', '') and '(sans taux)' in marks.get('Camille', '') and '(partiel)' in marks.get('Total', '') and '(' not in marks.get('Alice', '('), marks)
        axe_check(pg, 'onglet Budget avec un total partiel')
        esc()
        # RG-57 dans la fiche d'une ressource : aucun jour avec taux, « sans taux » seul ; coût partiel, montant + « (sans taux) ».
        pg.click('button[data-click="openResources"]'); pg.wait_for_timeout(100)
        pg.click('#res-win button[data-click="openResourceSheet"] >> nth=1'); pg.wait_for_timeout(120)
        cell = sp(pg.inner_text('#rs-win table.manage tbody td:last-child'))
        check('RG-57 : Bob n\'a aucun jour avec taux, sa colonne Coût dit « sans taux » sans 0,00 €', cell == 'sans taux', cell)
        esc()
        # Profil « Sans taux encore » : une seule ligne, à partir du mercredi 7 janvier (2 jours sur les 4 de la tâche B).
        pg.click('#btn-profiles'); pg.wait_for_timeout(120)
        pg.click('#rl-pP2-add'); pg.wait_for_timeout(100)
        pg.fill('#rl-pP2-rate-0', '500'); pg.press('#rl-pP2-rate-0', 'Tab'); pg.wait_for_timeout(100)
        pg.click('#rl-pP2-add'); pg.wait_for_timeout(100)
        pg.fill('#rl-pP2-from-1', '2026-01-07'); pg.press('#rl-pP2-from-1', 'Tab'); pg.wait_for_timeout(100)
        pg.click('#rl-pP2 button.icon >> nth=0'); pg.wait_for_timeout(100)
        esc()
        pg.click('#res-win button[data-click="openResourceSheet"] >> nth=1'); pg.wait_for_timeout(120)
        cell = sp(pg.inner_text('#rs-win table.manage tbody td:last-child'))
        check('RG-57 : coût partiel de Bob, 2 j x 500,00 € = 1 000,00 € suivi de « (sans taux) »', cell == '1 000,00 € (sans taux)', cell)
        esc(); esc()

        # Fichiers refusés.
        for name, needle in [('refus-taux-negatif.json', 'Profil n° 1'), ('refus-taux-profil-inconnu.json', 'Directeur')]:
            pg.set_input_files('#file-input', str(fx / name)); pg.wait_for_selector('dialog[open]')
            msg = sp(pg.locator('dialog[open]').last.inner_text())
            check(f'R-98 : {name} refusé en nommant la cause', needle in msg, msg)
            while pg.locator('dialog[open]').count():
                esc()

        check('aucune erreur JavaScript ni violation CSP', not errors, errors)
        browser.close()

    ok = sum(1 for _, v in results if v)
    print(f'\n{ok}/{len(results)} vérifications réussies.')
    sys.exit(0 if ok == len(results) else 1)


if __name__ == '__main__':
    main()
