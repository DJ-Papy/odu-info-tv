"""Q1 (offre) et Q3 (consommation) : calcule les tables et les écrit dans data/clean/.

Usage : python -m pipeline.run_q1_q3
"""

from __future__ import annotations

import pandas as pd

from pipeline import indicateurs as ind
from pipeline import sources as src

SORTIE = src.RACINE / "data" / "clean"
JT = "journaux télévisés"


def main() -> dict[str, pd.DataFrame]:
    SORTIE.mkdir(parents=True, exist_ok=True)
    oc = src.charger_offre_conso()
    rdt = ind.rendement(oc)

    tendances = pd.concat([
        ind.bilan_par_regime(oc, JT),
        ind.bilan_par_regime(oc, JT, exclure=(2020,)),  # sensibilité : sans l'année COVID
    ], ignore_index=True)

    vol = src.ina_volumes_annuels(src.charger_ina())
    tot = ind.ina_total(vol)
    tend_ina = pd.DataFrame([
        {"serie": "minutes_par_jour_5_jt", "periode": "2000-2019", **ind.tendance(
            tot.query("annee <= 2019").annee, tot.query("annee <= 2019").minutes_par_jour_5_jt)},
        {"serie": "sujets_par_jour_5_jt", "periode": "2000-2019", **ind.tendance(
            tot.query("annee <= 2019").annee, tot.query("annee <= 2019").sujets_par_jour_5_jt)},
    ])

    tables = {
        "oc_parts": oc,
        "oc_rendement": rdt,
        "oc_rupture_2010_2011": ind.rupture(oc),
        "jt_tendances_par_regime": tendances,
        "ina_volumes_par_chaine": vol,
        "ina_volumes_5_jt": tot,
        "ina_tendances": tend_ina,
    }
    for nom, t in tables.items():
        t.to_csv(SORTIE / f"{nom}.csv", index=False, float_format="%.4f")
    return tables


if __name__ == "__main__":
    t = main()
    pd.set_option("display.width", 200, "display.max_columns", 30)
    print(t["jt_tendances_par_regime"].round(3).to_string(index=False))
    print(t["oc_rupture_2010_2011"].round(2).to_string(index=False))
    print(t["ina_volumes_5_jt"].round(1).to_string(index=False))
    print(t["ina_tendances"].round(3).to_string(index=False))
