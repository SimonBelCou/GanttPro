"""Ouvre GanttPro dans le WebKit de Playwright, pour faire une recette « Safari » sans Mac ni iPad.

Rôle : la fiche docs/recettes/webkit-01-clic-apres-saisie.md demande Safari. Safari repose sur le moteur
WebKit, que Playwright fournit aussi sous Windows et Linux (navigateur de test, pas Safari lui-même).
Ce script ouvre GanttPro.html dans une fenêtre WebKit visible et rend la main à la personne qui recette.

Limite : le WebKit de Playwright n'affiche pas de sélecteur de fichiers. Quand on clique « Importer »,
le script répond à la demande avec le fichier d'essai (par défaut tests/fixtures/projet-atlas-budget.json)
et l'écrit dans la console : c'est la preuve que le clic a bien atteint le champ de fichier.

Entrée : facultative, chemin d'un autre fichier d'essai (fictif) à fournir à « Importer ».
Sortie : aucune ; le script se termine quand on ferme la fenêtre WebKit.
Prérequis : pip install playwright, puis python -m playwright install webkit.
Usage : python tools/recette_webkit.py [fichier_essai.json]

Appelle : playwright.sync_api (bibliothèque externe).
Appelée par : la personne qui recette (docs/recettes/webkit-01-clic-apres-saisie.md).
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parent.parent
PAGE = RACINE / "GanttPro.html"
ESSAI_PAR_DEFAUT = RACINE / "tests" / "fixtures" / "projet-atlas-budget.json"


def main() -> int:
    """Ouvre la fenêtre WebKit et attend sa fermeture. Renvoie le code de sortie."""
    essai = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ESSAI_PAR_DEFAUT
    if not PAGE.is_file():
        print(f"Introuvable : {PAGE}. Lancez d'abord python tools/build.py.")
        return 1
    if not essai.is_file():
        print(f"Fichier d'essai introuvable : {essai}")
        return 1

    def fournir_fichier(demande):
        """Remplace le sélecteur de fichiers absent : donne le fichier d'essai à « Importer »."""
        print(f"Importer : demande de fichier reçue, fichier fourni : {essai.name}", flush=True)
        demande.set_files(str(essai))

    with sync_playwright() as p:
        navigateur = p.webkit.launch(headless=False)
        page = navigateur.new_page(viewport=None)
        page.on("filechooser", fournir_fichier)
        page.goto(PAGE.as_uri())
        print("Fenêtre WebKit ouverte. Fermez-la pour terminer.", flush=True)
        page.wait_for_event("close", timeout=0)
        navigateur.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
