"""Refait les captures d'écran de docs/img/ (guide utilisateur et README) dans Chromium.

Rôle : des captures reproductibles, à relancer quand l'interface change, au lieu d'images faites à la main.
Données : le projet fictif tests/fixtures/projet-atlas-budget.json, chargé SANS ses montants (le guide illustre ici
le planning). L'heure est figée au 5 octobre 2026 pour que « Aujourd'hui », les retards et les conflits ne bougent pas.

Entrée : aucune (OpenPilojet.html doit être construit). Sortie : les huit fichiers PNG de docs/img/, réécrits.
Limite : le rendu des polices dépend du poste ; ces images ne sont donc pas contrôlées en CI.
Usage : python3 tools/build.py && python3 tools/captures.py
"""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parent.parent
PAGE = RACINE / 'OpenPilojet.html'
PROJET = RACINE / 'tests' / 'fixtures' / 'projet-atlas-budget.json'
SORTIE = RACINE / 'docs' / 'img'
DATE_FIGEE = '2026-10-05T10:00:00'
LARGEUR, HAUTEUR = 1440, 900


def projet_sans_montants():
    """Renvoie le projet fictif en JSON (octets), sans budget, coût réel ni provision. Appelée par : main()."""
    d = json.loads(PROJET.read_text(encoding='utf-8'))
    d['name'] = 'Atlas – application de réservation'
    d['desc'] = 'Projet fictif.'
    d['baselines'] = []  # une baseline contient aussi des montants
    d.pop('provision', None)
    for t in d['tasks']:
        for champ in ('budget', 'actual'):
            t.pop(champ, None)
    return json.dumps(d, ensure_ascii=False).encode('utf-8')


def main():
    """Ouvre le projet, met l'interface dans chaque état et enregistre l'image. Appelle : projet_sans_montants()."""
    with sync_playwright() as p:
        # --lang : sans lui, les champs de date de Chromium s'affichent à l'américaine (mois/jour/année).
        nav = p.chromium.launch(args=['--lang=fr-FR'])
        pg = nav.new_context(viewport={'width': LARGEUR, 'height': HAUTEUR}, locale='fr-FR',
                             color_scheme='light', reduced_motion='reduce').new_page()
        erreurs = []
        pg.on('pageerror', lambda e: erreurs.append(str(e)))
        pg.clock.set_fixed_time(DATE_FIGEE)
        pg.goto(PAGE.as_uri())
        pg.wait_for_selector('#task-rows tr')
        pg.set_input_files('#file-input', files=[{'name': 'atlas.json', 'mimeType': 'application/json',
                                                  'buffer': projet_sans_montants()}])
        pg.locator('dialog[open] button:has-text("Remplacer le projet ouvert")').first.click()
        pg.wait_for_selector('#task-rows tr[data-id="B2"]')
        if pg.is_visible('#alerts'):  # la liste des alertes pousserait le Gantt hors de l'image
            pg.click('#alerts button.close')

        def image(nom, zone=None):
            """Enregistre la page (ou l'élément `zone`) sous docs/img/<nom>.png."""
            pg.wait_for_timeout(300)
            cible = pg.locator(zone).last if zone else pg
            cible.screenshot(path=str(SORTIE / f'{nom}.png'), animations='disabled')

        def fermer():
            """Ferme la fenêtre ouverte."""
            pg.keyboard.press('Escape')
            pg.wait_for_selector('dialog[open]', state='detached')

        def fenetre(nom, action, avant=None):
            """Ouvre une fenêtre par son bouton `data-click`, la capture puis la ferme."""
            pg.click(f'button[data-click="{action}"]')
            pg.wait_for_selector('dialog[open]')
            if avant:
                avant()
            image(nom, 'dialog[open]')
            fermer()

        image('02-principal')
        fenetre('05-resoudre', 'openResolve')
        fenetre('07-charge', 'openDashboard', lambda: pg.get_by_role('tab', name='Charge').click())
        fenetre('08-rapport', 'openReport')
        fenetre('09-calendrier', 'openCalendar')
        pg.click('#btn-file')
        fenetre('16-export', 'exportFile')

        pg.click('#task-rows tr[data-id="B2"] button.select')
        pg.wait_for_selector('#editor:not([hidden])')
        image('03-edition')
        pg.keyboard.press('Escape')
        pg.wait_for_selector('#editor', state='hidden')

        pg.click('#btn-filters')
        pg.locator('#filters-panel').get_by_text('En retard', exact=True).click()
        pg.click('#btn-filters')  # panneau replié : les pastilles suffisent, la liste doit être visible
        pg.select_option('#group-by', 'res')
        image('13-filtres-groupes')
        nav.close()
        if erreurs:
            raise SystemExit(f'Erreurs JavaScript pendant les captures : {erreurs}')


if __name__ == '__main__':
    main()
