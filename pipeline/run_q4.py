"""Q4 : ce que les Français déclarent de leur information (baromètre Arcom 2023 et 2025).

Usage : python -m pipeline.run_q4
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from pipeline import arcom as a

SORTIE = a.RACINE / "data" / "clean"


def holm(pvaleurs: pd.Series) -> pd.Series:
    """Correction de Holm-Bonferroni (comparaisons multiples) : True si significatif à 5 %."""
    ordre = pvaleurs.sort_values()
    m = len(ordre)
    seuils = 0.05 / (m - np.arange(m))
    ok = (ordre.values <= seuils)
    ok = np.minimum.accumulate(ok)  # dès qu'un test échoue, les suivants échouent
    return pd.Series(ok, index=ordre.index).reindex(pvaleurs.index)


def main() -> dict[str, pd.DataFrame]:
    from scipy.stats import norm

    SORTIE.mkdir(parents=True, exist_ok=True)
    df = a.charger()
    quot = [f"quotidien_{m}" for m in a.MODES]
    hebdo = [f"hebdo_{m}" for m in a.MODES]

    freq = a.tableau(df, quot + hebdo, ["vague"])
    freq_age = a.tableau(df, quot, ["vague", "age"])
    freq_age_commun = a.tableau(df, quot, ["vague", "age_commun"])

    ecarts = pd.concat([
        a.ecart_vagues(freq[freq.indicateur.isin(quot)], ["vague"]).assign(age_commun="Ensemble"),
        a.ecart_vagues(freq_age_commun, ["vague", "age_commun"]),
    ], ignore_index=True)
    ecarts["p_valeur"] = 2 * norm.sf(ecarts.z.abs())
    ecarts["significatif_holm"] = holm(ecarts.p_valeur)

    # Mode préféré (2025) / principal (2023) : base = s'informe régulièrement
    pref = df[df.mode_prefere.notna()].copy()
    familles = sorted(pref.famille_preferee.unique())
    for f in familles:
        pref[f"famille={f}"] = (pref.famille_preferee == f).astype(float)
    for m in sorted(pref.mode_prefere.unique()):
        pref[f"mode={m}"] = (pref.mode_prefere == m).astype(float)
    cols_f = [f"famille={f}" for f in familles]
    cols_m = [c for c in pref.columns if c.startswith("mode=")]
    prefere = pd.concat([
        a.tableau(pref, cols_f + cols_m, ["vague"]).assign(age_commun="Ensemble"),
        a.tableau(pref, cols_f, ["vague", "age_commun"]),
    ], ignore_index=True)
    prefere_age = a.tableau(pref, cols_f, ["vague", "age"])

    # JT regardés régulièrement : base = questionnaire long (intéressés par l'information générale)
    jt = pd.concat([
        a.tableau(df, ["jt_national", "jt_soir"], ["vague"]).assign(age_commun="Ensemble"),
        a.tableau(df, ["jt_national", "jt_soir"], ["vague", "age_commun"]),
    ], ignore_index=True)
    jt_age = a.tableau(df, ["jt_national"], ["vague", "age"])

    tables = {
        "q4_frequence_par_mode": freq,
        "q4_quotidien_par_age": freq_age,
        "q4_ecarts_2023_2025": ecarts,
        "q4_mode_prefere": prefere,
        "q4_mode_prefere_par_age": prefere_age,
        "q4_jt_regardes": jt,
        "q4_jt_regardes_par_age": jt_age,
    }
    for nom, t in tables.items():
        t.to_csv(SORTIE / f"{nom}.csv", index=False, float_format="%.4f")
    return tables


if __name__ == "__main__":
    t = main()
    pd.set_option("display.width", 220, "display.max_rows", 200)
    f = t["q4_frequence_par_mode"].assign(p=lambda x: (x.p * 100).round(1))
    print(f.pivot(index="indicateur", columns="vague", values="p"))
    e = t["q4_ecarts_2023_2025"]
    print(e[["age_commun", "indicateur", "p_2023", "p_2025", "ecart_pt", "se_pt", "significatif_5pct",
             "significatif_holm"]].round(3).to_string(index=False))
