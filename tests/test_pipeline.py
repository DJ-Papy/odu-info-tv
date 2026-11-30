"""Contrôles de qualité des sources et contre-vérification des calculs Q1/Q3.

Ces tests demandent les fichiers bruts (python scripts/telecharger_donnees.py) ;
sans eux, ils sont ignorés.
"""

import pandas as pd
import pytest
from openpyxl import load_workbook

from pipeline import indicateurs as ind
from pipeline import sources as src

pytestmark = pytest.mark.skipif(
    not src.FICHIER_AUDIENCE.exists() or not any(src.DOSSIER_INA.glob("*.csv")),
    reason="fichiers bruts absents : lancer scripts/telecharger_donnees.py",
)
JT = "journaux télévisés"


@pytest.fixture(scope="module")
def oc():
    return src.charger_offre_conso()


@pytest.fixture(scope="module")
def ina():
    return src.charger_ina()


# --- Onglet O&C du CNC ---------------------------------------------------------

def test_oc_annees_continues_et_genres_complets(oc):
    annees = sorted(oc.annee.unique())
    assert annees == list(range(1998, annees[-1] + 1)) and annees[-1] >= 2025
    assert (oc.groupby(["annee", "mesure"]).genre.nunique() == 10).all()


def test_oc_parts_somment_a_100(oc):
    # Tolérance de 1 point : arrondis du producteur (au dixième, ou à l'unité en 2018-2023).
    sommes = oc.groupby(["annee", "mesure"]).part.sum()
    assert sommes.between(99, 101).all(), sommes[~sommes.between(99, 101)]


def test_oc_contre_lecture_independante(oc):
    """Relit les cellules JT avec openpyxl (sans pandas) et compare au pipeline."""
    ws = load_workbook(src.FICHIER_AUDIENCE, data_only=True, read_only=True)["O&C"]
    lignes = [[c for c in r] for r in ws.iter_rows(values_only=True)]
    titres = {"offre": "Structure de l'offre TV", "conso": "Structure de la consommation TV"}
    for mesure, titre in titres.items():
        i = next(k for k, r in enumerate(lignes) if str(r[0] or "").startswith(titre))
        i_annees = next(k for k in range(i + 1, i + 5) if isinstance(lignes[k][1], (int, float)))
        i_jt = next(k for k in range(i_annees, i_annees + 12) if str(lignes[k][0]).strip() == JT)
        for annee, valeur in zip(lignes[i_annees][1:], lignes[i_jt][1:]):
            if annee is None:
                continue
            p = oc.query("mesure == @mesure and genre == @JT and annee == @annee").part.item()
            assert p == pytest.approx(float(valeur), abs=1e-9)


def test_oc_regimes(oc):
    assert set(oc.query("annee <= 2010").regime) == {"R1 historique (6 chaînes)"}
    assert set(oc.query("annee >= 2011").regime) == {"R2 TNT (hors chaînes info)"}


def test_oc_arrondis_2018_2023_signales(oc):
    assert oc.query("2018 <= annee <= 2023").arrondi_unite.all()
    assert not oc.query("annee <= 2017 or annee >= 2024").arrondi_unite.any()


def test_rendement_jt(oc):
    r = ind.rendement(oc).query("genre == @JT").set_index("annee")
    assert r.loc[2010, "rendement"] == pytest.approx(13.4 / 5.2)
    assert r.loc[2011, "rendement"] == pytest.approx(11.1 / 2.3)


# --- INA ---------------------------------------------------------------------

def test_ina_schema(ina):
    d = ina.sql("""SELECT count(DISTINCT chaine) c, count(DISTINCT theme) t, min(jour) mi, max(jour) ma,
                   min(nb_sujets) s, min(duree_s) d FROM ina""").df().iloc[0]
    assert (d.c, d.t) == (5, 14)
    assert str(d.mi)[:10] == "2000-01-01" and str(d.ma)[:10] == "2020-12-31"
    assert d.s >= 1 and d.d >= 1


def test_ina_volumes_contre_calcul_pandas(ina):
    """Recalcule les volumes annuels avec pandas (sans DuckDB) et compare."""
    brut = pd.read_csv(next(src.DOSSIER_INA.glob("*.csv")), sep=";", header=None, encoding="latin-1")
    brut["jour"] = pd.to_datetime(brut[0], format="%d/%m/%Y")
    par_jour = brut.groupby([1, "jour"])[[4, 5]].sum().reset_index()
    par_jour["annee"] = par_jour.jour.dt.year.astype("int64")
    attendu = par_jour.groupby(["annee", 1])[5].mean().div(60)
    vol = src.ina_volumes_annuels(ina).set_index(["annee", "chaine"]).minutes_par_jour
    pd.testing.assert_series_equal(vol.sort_index(), attendu.sort_index(), check_names=False, atol=1e-9)
