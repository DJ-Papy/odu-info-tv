"""Construit le site statique de la v2 dans _site/ (publié sur la branche gh-pages).

Usage : python scripts/construire_site.py

Prérequis : les tables data/clean/ à jour (pipeline.run_q1_q3, run_q2, run_q4) et Quarto.
Le site contient : la page d'accueil, le rapport, le tableau de bord, les tables CSV et les archives de
la v1 (page de présentation, guide méthodologique, rapport et présentation à télécharger).
Les polices (style/polices/*.woff2, licence SIL OFL) sont intégrées aux pages via style/polices.html,
généré ici : chaque page HTML reste un fichier autonome, lisible hors ligne.
"""

from __future__ import annotations

import base64
import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
POLICES = RACINE / "style" / "polices"
# (famille, fichier, graisses, largeurs, style)
FACES = [
    ("Archivo", "archivo-latin-wdth-wght.woff2", "100 900", "62% 125%", "normal"),
    ("Source Serif 4", "source-serif-4-latin-wght.woff2", "200 900", "100%", "normal"),
    ("Source Serif 4", "source-serif-4-latin-wght-italique.woff2", "200 900", "100%", "italic"),
]
SITE = RACINE / "_site"
PAGES = {  # source Quarto → nom dans le site
    RACINE / "site" / "index.qmd": "index.html",
    RACINE / "rapport" / "rapport.qmd": "rapport.html",
    RACINE / "tableau-de-bord" / "index.qmd": "tableau-de-bord.html",
    RACINE / "site" / "archives.qmd": "archives.html",
    RACINE / "site" / "guide-v1.qmd": "guide-v1.html",
}
ARCHIVES_V1 = RACINE / "archive" / "v1"
MARQUE_ETAT = "RÉPUBLIQUE FRANÇAISE"  # réservée aux services de l'État : retirée des copies publiées


def generer_polices() -> Path:
    """Écrit style/polices.html : les @font-face avec les polices encodées en base64."""
    regles = []
    for famille, fichier, graisses, largeurs, style in FACES:
        donnees = base64.b64encode((POLICES / fichier).read_bytes()).decode("ascii")
        regles.append(
            f"@font-face{{font-family:'{famille}';font-style:{style};font-weight:{graisses};"
            f"font-stretch:{largeurs};font-display:swap;"
            f"src:url(data:font/woff2;base64,{donnees}) format('woff2');}}")
    cible = RACINE / "style" / "polices.html"
    cible.write_text("<style>\n" + "\n".join(regles) + "\n</style>\n", encoding="utf-8")
    return cible


def copier_archives(cible: Path) -> list[Path]:
    """Copie les documents de la v1 dans le site, sans la mention « RÉPUBLIQUE FRANÇAISE ».

    C'est la seule modification : les originaux restent dans archive/v1/ et au tag v1.0.
    """
    from docx import Document
    from pptx import Presentation

    cible.mkdir(parents=True, exist_ok=True)
    rapport = Document(ARCHIVES_V1 / "docs" / "ODU_S4_Rapport.docx")
    for par in rapport.paragraphs:
        if par.text.strip() == MARQUE_ETAT:
            par._p.getparent().remove(par._p)
    rapport.save(cible / "ODU_S4_Rapport.docx")
    presentation = Presentation(ARCHIVES_V1 / "docs" / "ODU_S4_Presentation.pptx")
    for diapo in presentation.slides:
        for forme in diapo.shapes:
            if forme.has_text_frame:
                for par in list(forme.text_frame.paragraphs):
                    if par.text.strip() == MARQUE_ETAT:
                        par._p.getparent().remove(par._p)
    presentation.save(cible / "ODU_S4_Presentation.pptx")
    shutil.copy2(ARCHIVES_V1 / "datapackage.json", cible / "datapackage.json")
    return sorted(cible.iterdir())


def main() -> int:
    generer_polices()
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "donnees").mkdir(parents=True)
    copier_archives(SITE / "archives" / "v1")  # avant le rendu : la page d'archives affiche leur taille
    for source, cible in PAGES.items():
        print(f"rendu de {source.relative_to(RACINE)}")
        subprocess.run(["quarto", "render", source.name], cwd=source.parent, check=True)
        shutil.copy2(source.with_suffix(".html"), SITE / cible)
    for csv in sorted((RACINE / "data" / "clean").glob("*.csv")):
        shutil.copy2(csv, SITE / "donnees" / csv.name)
    shutil.copy2(RACINE / "data" / "metadata" / "sources.csv", SITE / "donnees" / "sources.csv")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")  # servir les fichiers tels quels
    print(f"site construit dans {SITE.relative_to(RACINE)}/ : "
          f"{len(list(SITE.rglob('*')))} fichiers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
