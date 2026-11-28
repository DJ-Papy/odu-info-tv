"""Q2 : contrôles des indicateurs thématiques INA."""

import numpy as np
import pandas as pd
import pytest

from pipeline import run_q2 as q
from pipeline import sources as src

pytestmark = pytest.mark.skipif(not any(src.DOSSIER_INA.glob("*.csv")),
                                reason="CSV INA absent : lancer scripts/telecharger_donnees.py")


@pytest.fixture(scope="module")
def an():
    return q.themes_par(src.charger_ina(), "annee")


def test_parts_somment_a_un(an):
    p = q.parts(an, ["annee", "chaine"])
    assert np.allclose(p.groupby(["annee", "chaine"]).part.sum(), 1.0)
    assert p.theme.nunique() == 14


def test_distance_js_proprietes():
    p = pd.DataFrame({"annee": 2000, "chaine": ["A", "A", "B", "B", "C", "C"],
                      "theme": ["x", "y", "x", "y", "x", "y"], "part": [0.5, 0.5, 0.5, 0.5, 1.0, 0.0]})
    d = q.proximite(p).set_index(["chaine_a", "chaine_b"]).distance_js
    assert d[("A", "B")] == pytest.approx(0.0)
    assert 0 < d[("A", "C")] < 1


def test_distance_js_contre_calcul(an):
    """Recalcule une distance à la main (formule de Jensen-Shannon, log base 2)."""
    p = q.parts(an, ["annee", "chaine"]).query("annee == 2010")
    w = p.pivot(index="chaine", columns="theme", values="part").fillna(0)
    a, b = w.loc["TF1"].values, w.loc["France 2"].values
    m = (a + b) / 2
    kl = lambda x, y: np.sum(np.where(x > 0, x * np.log2(np.where(x > 0, x, 1) / y), 0))
    attendu = np.sqrt((kl(a, m) + kl(b, m)) / 2)
    d = q.proximite(p).query("chaine_a == 'France 2' and chaine_b == 'TF1'").distance_js.item()
    assert d == pytest.approx(attendu, abs=1e-9)


def test_pic_principal_covid():
    mois = q.themes_par(src.charger_ina(), "mois")
    p = q.parts(mois, ["mois"])
    top = q.pics(p).iloc[0]
    assert top.theme == "Santé" and str(top.mois)[:7] in ("2020-03", "2020-04")


def test_faits_divers_2003_2012_ordre_de_grandeur(an):
    """Le Monde (2013), d'après l'INA : faits divers +73 % en dix ans. On retrouve un ordre de grandeur proche."""
    s = an.query("theme == 'Faits divers'").groupby("annee").sujets.sum()
    assert 1.5 < s[2012] / s[2003] < 1.9


def test_chiffres_ecrits_en_dur_dans_le_tableau_de_bord():
    """Les titres des indicateurs du tableau de bord ne peuvent pas être calculés : on vérifie qu'ils
    restent cohérents avec les données."""
    from pipeline.chiffres import calculer
    C = calculer()
    assert round(C["ina_min_debut"]) == 112
