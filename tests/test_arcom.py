"""Q4 : validation de l'harmonisation Arcom contre les chiffres publiés par l'Arcom.

Si le recodage des deux bases (correspondance des colonnes, pondération, traitement des
questions non posées) était faux, on ne retrouverait pas les chiffres des rapports.
Ces tests demandent les fichiers bruts (python scripts/telecharger_donnees.py).
"""

import numpy as np
import pandas as pd
import pytest

from pipeline import arcom as a

pytestmark = pytest.mark.skipif(not (a.BASE_2023.exists() and a.BASE_2025.exists()),
                                reason="bases Arcom absentes : lancer scripts/telecharger_donnees.py")


@pytest.fixture(scope="module")
def df():
    return a.charger()


def pct(d, col):
    m = d[col].notna()
    return 100 * np.average(d.loc[m, col].astype(float), weights=d.loc[m, "poids"])


# Rapport Arcom, mars 2024, p. 22 (base : ensemble) — « au moins une fois par jour »
PUBLIE_2023_QUOTIDIEN = {"television": 66, "radio": 51, "moteur_recherche": 49, "reseaux_sociaux": 47,
                         "portail": 39, "presse": 34, "plateformes_video": 26, "pure_player": 26}


@pytest.mark.parametrize("mode,attendu", PUBLIE_2023_QUOTIDIEN.items())
def test_2023_frequence_quotidienne_conforme_au_rapport(df, mode, attendu):
    assert pct(df[df.vague == 2023], f"quotidien_{mode}") == pytest.approx(attendu, abs=1)


def test_2023_television_hebdomadaire_80(df):
    assert pct(df[df.vague == 2023], "hebdo_television") == pytest.approx(80, abs=1)


def test_2023_followers_17_7(df):
    """Rapport 2024, annexe 4 : 17,7 % s'informent principalement via réseaux sociaux ou plateformes."""
    d = df[(df.vague == 2023) & df.mode_prefere.notna()]
    d = d.assign(f=(d.famille_preferee == "Réseaux sociaux, plateformes, IA").astype(float))
    assert pct(d, "f") == pytest.approx(17.7, abs=0.3)


def test_2023_au_moins_un_jt_79(df):
    """Rapport 2024 : 79 % regardent régulièrement au moins un JT (y compris « autres »)."""
    d = df[(df.vague == 2023) & df.questionnaire_long]
    d = d.assign(f=(d.jt_soir.astype(bool) | d.jt_midi.astype(bool) | d.jt_autre.astype(bool)).astype(float))
    assert pct(d, "f") == pytest.approx(79, abs=1)


def test_2025_moins_de_25_ans_reseaux_54(df):
    """Arcom 2026 (presse) : réseaux sociaux, plateformes et IA = principal accès pour 54 % des moins de 25 ans."""
    d = df[(df.vague == 2025) & df.mode_prefere.notna() & (df.age_commun == "15-24")]
    d = d.assign(f=(d.famille_preferee == "Réseaux sociaux, plateformes, IA").astype(float))
    assert pct(d, "f") == pytest.approx(54, abs=1)


def test_2025_medias_traditionnels_62(df):
    """Arcom 2026 (presse) : TV, radio ou presse = premier moyen de s'informer pour 62 %."""
    d = df[(df.vague == 2025) & df.mode_prefere.notna()]
    d = d.assign(f=(d.famille_preferee == "TV, radio, presse").astype(float))
    assert pct(d, "f") == pytest.approx(62, abs=1)


def test_mode_prefere_est_utilise(df):
    """Contrôle de la correspondance des colonnes : on utilise forcément son mode préféré."""
    for v, d in df[df.mode_prefere.isin(a.MODES)].groupby("vague"):
        utilise = d.apply(lambda r: r[f"freq_{r.mode_prefere}"] not in ("jamais", None, np.nan), axis=1)
        assert utilise.mean() > 0.99, v


def test_ia_absente_en_2023(df):
    assert df.loc[df.vague == 2023, "quotidien_ia_conversationnelle"].isna().all()
    assert df.loc[df.vague == 2025, "quotidien_ia_conversationnelle"].notna().all()


def test_proportion_et_intervalle():
    y = pd.Series([1, 0, 1, 1]); w = pd.Series([1.0, 1.0, 1.0, 1.0])
    r = a.proportion(y, w)
    assert r["p"] == pytest.approx(0.75) and r["n_eff"] == pytest.approx(4)
    assert r["ic_bas"] < r["p"] < r["ic_haut"]
    w2 = pd.Series([3.0, 1.0, 1.0, 1.0])  # pondération inégale → effectif efficace plus petit
    assert a.proportion(y, w2)["n_eff"] < 4
