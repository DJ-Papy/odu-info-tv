"""Q4 : baromètre Arcom « Les Français et l'information » (vagues 2023 et 2025).

Les deux bases n'ont pas le même format :
- 2023 (.xlsx) : une colonne par mode d'information, valeur = code de fréquence (1 à 6) ;
- 2025 (.csv) : réponses « à plat », plusieurs colonnes par mode, chacune contenant un code
  (codes détaillés + sous-totaux « ST »).
Ce module les ramène à une table harmonisée : une ligne par répondant, mêmes variables.

La correspondance entre les colonnes et les modes d'information a été établie, puis vérifiée,
à partir des tableaux récapitulatifs et du mode préféré (voir tests/test_arcom.py).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
DOSSIER = RACINE / "data" / "raw" / "arcom"
BASE_2023 = DOSSIER / "2024_les_francais_et_l_information_arcom_base_anonymisee_complete.xlsx"
BASE_2025 = DOSSIER / "2026_les_francais_et_l_information_2eme_edition_arcom_base_anonymisee_complete.csv"

# Ordre des modes dans les deux bases (colonnes NEWS1_R_1..8 en 2023, NEWS1_R5_1..9 en 2025).
MODES = ["radio", "television", "presse", "pure_player", "moteur_recherche", "portail",
         "reseaux_sociaux", "plateformes_video", "ia_conversationnelle"]
MODES_EN_LIGNE = MODES[3:]  # non posés aux répondants par téléphone en 2023
LIBELLES_MODES = {
    "radio": "Radio ou podcasts", "television": "Télévision", "presse": "Journaux, magazines",
    "pure_player": "Médias uniquement en ligne", "moteur_recherche": "Moteur de recherche",
    "portail": "Portail d'actualité", "reseaux_sociaux": "Réseaux sociaux",
    "plateformes_video": "Plateformes vidéo", "ia_conversationnelle": "IA conversationnelle",
    "site_media": "Site ou appli d'un média",
}

FREQUENCES = ["plusieurs_par_jour", "quotidien", "hebdomadaire", "mensuel", "moins_souvent", "jamais"]

AGES_2023 = {1: "15-17", 2: "18-24", 3: "25-34", 4: "35-44", 5: "45-59", 6: "60-69", 7: "70+"}
AGES_2025 = {1: "15-17", 2: "18-24", 3: "25-34", 4: "35-49", 5: "50-64", 6: "65+"}
# Seul découpage commun aux deux vagues : les bornes au-delà de 35 ans diffèrent.
AGE_COMMUN = {"15-17": "15-24", "18-24": "15-24", "25-34": "25-34"}

# Mode préféré / principal (NEWS1BIS) : codes → mode
PREFERE_2023 = {1: "radio", 2: "television", 3: "presse", 4: "site_media", 5: "pure_player",
                6: "moteur_recherche", 7: "portail", 8: "reseaux_sociaux", 9: "plateformes_video"}
PREFERE_2025 = {4: "radio", 5: "television", 6: "presse", 7: "pure_player", 8: "moteur_recherche",
                9: "portail", 10: "reseaux_sociaux", 11: "plateformes_video", 12: "ia_conversationnelle"}
FAMILLES = {"radio": "TV, radio, presse", "television": "TV, radio, presse", "presse": "TV, radio, presse",
            "reseaux_sociaux": "Réseaux sociaux, plateformes, IA",
            "plateformes_video": "Réseaux sociaux, plateformes, IA",
            "ia_conversationnelle": "Réseaux sociaux, plateformes, IA"}

# JT nationaux listés dans TV2A (base : questionnaire long = intéressés par l'information générale)
JT_2023 = {"soir": [1, 2, 3, 4, 5], "midi": [6, 7, 8, 9], "autre": [10]}
JT_2025 = {"soir": [4, 5, 6, 7, 12], "midi": [8, 9, 10, 11], "autre": [13, 15]}


def _num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(",", "."), errors="coerce")


def _colonnes(df: pd.DataFrame, prefixe: str) -> pd.DataFrame:
    return df[[c for c in df.columns if c.startswith(prefixe)]]


def _contient(df: pd.DataFrame, prefixe: str, codes) -> pd.Series:
    return _colonnes(df, prefixe).isin(list(codes)).any(axis=1)


def charger_2023(fichier: Path = BASE_2023) -> pd.DataFrame:
    d = pd.read_excel(fichier)
    out = pd.DataFrame({
        "vague": 2023,
        "poids": _num(d["POIDS03"]),
        "age": d["RS2C_RECODE_AG_R"].map(AGES_2023),
        "questionnaire_long": d["VERSION_QUESTIO_R"].eq(1),
        "telephone": d["SOURCE_BASE_R1"].eq(1),
    })
    codes = dict(zip(range(1, 7), FREQUENCES))
    for i, mode in enumerate(MODES[:8], start=1):
        f = d[f"NEWS1_R_{i}"].map(codes)
        if mode in MODES_EN_LIGNE:
            f = f.mask(f.isna() & out.telephone, "non_pose")
        out[f"freq_{mode}"] = f
    out["freq_ia_conversationnelle"] = np.nan  # mode absent du questionnaire 2023
    out["mode_prefere"] = d["NEWS1BIS_R"].map(PREFERE_2023)
    tv2 = _colonnes(d, "TV2AR_R_")
    for nom, codes_jt in JT_2023.items():
        out[f"jt_{nom}"] = tv2.isin(codes_jt).any(axis=1).where(out.questionnaire_long)
    return out


def charger_2025(fichier: Path = BASE_2025) -> pd.DataFrame:
    d = pd.read_csv(fichier, sep=";", low_memory=False)
    out = pd.DataFrame({
        "vague": 2025,
        "poids": _num(d["POIDS"]),
        "age": d["RS2C_RECODE_AGE"].map(AGES_2025),
        "questionnaire_long": d["VERSION_QUESTIO_R"].eq(1),
        "telephone": d["PAGE_R_2"].eq(2),
    })
    codes = dict(zip(range(5, 11), FREQUENCES))  # 1-4 = sous-totaux « ST », ignorés
    for i, mode in enumerate(MODES, start=1):
        bloc = _colonnes(d, f"NEWS1_R5_{i}_")
        detail = bloc.where(bloc.isin(list(codes))).max(axis=1)
        out[f"freq_{mode}"] = detail.map(codes)
    pref = _colonnes(d, "NEWS1BIS_R1_")
    out["mode_prefere"] = pref.where(pref.isin(list(PREFERE_2025))).max(axis=1).map(PREFERE_2025)
    tv2 = _colonnes(d, "TV2AR_R_")
    for nom, codes_jt in JT_2025.items():
        out[f"jt_{nom}"] = tv2.isin(codes_jt).any(axis=1).where(out.questionnaire_long)
    return out


def charger() -> pd.DataFrame:
    df = pd.concat([charger_2023(), charger_2025()], ignore_index=True)
    df["age_commun"] = df["age"].map(AGE_COMMUN).fillna("35 et plus")
    df["famille_preferee"] = df["mode_prefere"].map(FAMILLES).fillna(
        df["mode_prefere"].notna().map({True: "Autres sources en ligne", False: None}))
    for mode in MODES:
        # « non_pose » (téléphone 2023, modes en ligne) compte comme non-usage, comme dans les
        # publications de l'Arcom ; une valeur manquante reste manquante.
        f = df[f"freq_{mode}"]
        df[f"quotidien_{mode}"] = f.isin(FREQUENCES[:2]).astype(float).where(f.notna())
        df[f"hebdo_{mode}"] = f.isin(FREQUENCES[:3]).astype(float).where(f.notna())
    df["jt_national"] = (df["jt_soir"].astype("boolean") | df["jt_midi"].astype("boolean")).astype(float)
    df.loc[~df.questionnaire_long, "jt_national"] = np.nan
    return df


# --- Estimation -------------------------------------------------------------------

def proportion(y: pd.Series, w: pd.Series) -> dict:
    """Proportion pondérée et IC à 95 % (Wilson) sur l'effectif efficace de Kish.

    L'effectif efficace n_eff = (Σw)² / Σw² tient compte de la perte de précision due à la
    pondération. Le plan de sondage détaillé (quotas, strates) n'étant pas publié, l'intervalle
    reste une approximation.
    """
    m = y.notna() & w.notna()
    y, w = y[m].astype(float), w[m]
    if len(y) == 0:
        return {"n": 0, "n_eff": 0.0, "p": np.nan, "ic_bas": np.nan, "ic_haut": np.nan}
    p = float(np.average(y, weights=w))
    n_eff = float(w.sum() ** 2 / (w ** 2).sum())
    z = 1.959964
    centre = (p + z * z / (2 * n_eff)) / (1 + z * z / n_eff)
    demi = z * np.sqrt(p * (1 - p) / n_eff + z * z / (4 * n_eff ** 2)) / (1 + z * z / n_eff)
    return {"n": int(m.sum()), "n_eff": n_eff, "p": p, "ic_bas": centre - demi, "ic_haut": centre + demi}


def tableau(df: pd.DataFrame, indicateurs: list[str], par: list[str]) -> pd.DataFrame:
    lignes = []
    for cles, g in df.groupby(par, dropna=False):
        cles = cles if isinstance(cles, tuple) else (cles,)
        for ind in indicateurs:
            lignes.append({**dict(zip(par, cles)), "indicateur": ind, **proportion(g[ind], g["poids"])})
    return pd.DataFrame(lignes)


def ecart_vagues(t: pd.DataFrame, par: list[str]) -> pd.DataFrame:
    """Écart 2025 − 2023 et test z (échantillons indépendants)."""
    cles = [c for c in par if c != "vague"] + ["indicateur"]
    a = t[t.vague == 2023].set_index(cles)
    b = t[t.vague == 2025].set_index(cles)
    se = lambda x: np.sqrt(x.p * (1 - x.p) / x.n_eff)
    out = pd.DataFrame({"p_2023": a.p, "p_2025": b.p, "ecart_pt": (b.p - a.p) * 100})
    out["se_pt"] = np.sqrt(se(a) ** 2 + se(b) ** 2) * 100
    out["z"] = out.ecart_pt / out.se_pt
    out["significatif_5pct"] = out.z.abs() > 1.96
    return out.dropna(subset=["p_2023", "p_2025"]).reset_index()
