"""Encarts « Comment lire ce graphique » : un par graphique, avec un exemple chiffré cohérent."""

import re
from pathlib import Path

import pytest

from pipeline import figures as F
from pipeline import lecture as L
from pipeline.figures import lire

RACINE = Path(__file__).resolve().parents[1]
PAGES = [RACINE / "rapport" / "rapport.qmd", RACINE / "tableau-de-bord" / "index.qmd", RACINE / "site" / "index.qmd"]


@pytest.mark.parametrize("nom", sorted(L.ENCARTS))
def test_encart_avec_exemple(nom):
    texte = L.texte(nom)
    assert "**Exemple :**" in texte
    assert re.search(r"\d", texte.split("**Exemple :**")[1]), "l'exemple doit citer un chiffre"
    assert hasattr(F, nom), "chaque encart correspond à un graphique de pipeline/figures.py"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.parent.name)
def test_chaque_graphique_a_son_encart(page):
    s = page.read_text(encoding="utf-8")
    graphiques = re.findall(r"F\.(" + "|".join(L.ENCARTS) + r")\(\)", s)
    encarts = re.findall(r'L\.encart\("([a-z_0-9]+)"\)', s)
    assert graphiques and sorted(graphiques) == sorted(encarts)


def test_exemple_rendement_coherent():
    r = lire("oc_rendement").query("annee == 2025 and genre == 'journaux télévisés'").iloc[0]
    assert r.rendement == pytest.approx(r.conso / r.offre, rel=1e-3)
    assert f"{r.rendement:.1f}".replace(".", ",") in L.texte("rendement_genres")
