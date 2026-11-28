"""Construit le site statique de la v2 dans _site/ (publié sur la branche gh-pages).

Usage : python scripts/construire_site.py

Prérequis : les tables data/clean/ à jour (pipeline.run_q1_q3, run_q2, run_q4) et Quarto.
Le site contient : la page d'accueil, le rapport, le tableau de bord et les tables CSV.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SITE = RACINE / "_site"
PAGES = {  # source Quarto → nom dans le site
    RACINE / "site" / "index.qmd": "index.html",
    RACINE / "rapport" / "rapport.qmd": "rapport.html",
    RACINE / "tableau-de-bord" / "index.qmd": "tableau-de-bord.html",
}


def main() -> int:
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "donnees").mkdir(parents=True)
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
