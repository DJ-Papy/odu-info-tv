"""Indicateurs Q1 (offre) et Q3 (consommation) : tendances par régime, rupture de 2011, rendement."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def tendance(annees, valeurs) -> dict:
    """Pente OLS (points de % par an) et son intervalle de confiance à 95 %.

    Limite : sur une série annuelle, les résidus sont souvent autocorrélés, ce qui rend
    l'intervalle trop étroit. On l'utilise comme ordre de grandeur, pas comme test fin.
    """
    x, y = np.asarray(annees, float), np.asarray(valeurs, float)
    r = stats.linregress(x, y)
    t = stats.t.ppf(0.975, len(x) - 2)
    return {"n": len(x), "pente": r.slope, "ic95_bas": r.slope - t * r.stderr,
            "ic95_haut": r.slope + t * r.stderr}


def pente_sous_arrondis(annees, valeurs, arrondi, n_sim: int = 5000, graine: int = 0) -> tuple[float, float]:
    """Plage (2,5 %-97,5 %) de la pente quand les valeurs arrondies à l'unité sont remplacées
    par une valeur tirée au hasard dans leur intervalle d'arrondi [v - 0,5 ; v + 0,5]."""
    rng = np.random.default_rng(graine)
    x, y, m = (np.asarray(a, float) for a in (annees, valeurs, arrondi))
    bruit = rng.uniform(-0.5, 0.5, size=(n_sim, len(y))) * m
    ys = y + bruit
    xc = x - x.mean()
    pentes = (ys - ys.mean(axis=1, keepdims=True)) @ xc / (xc @ xc)
    return float(np.percentile(pentes, 2.5)), float(np.percentile(pentes, 97.5))


def bilan_par_regime(oc: pd.DataFrame, genre: str, exclure: tuple[int, ...] = ()) -> pd.DataFrame:
    """Pour un genre : niveau de début et de fin, écart, pente et incertitudes, par mesure et régime."""
    lignes = []
    d = oc[(oc.genre == genre) & ~oc.annee.isin(exclure)]
    for (mesure, reg), g in d.groupby(["mesure", "regime"], sort=False):
        g = g.sort_values("annee")
        t = tendance(g.annee, g.part)
        bas, haut = pente_sous_arrondis(g.annee, g.part, g.arrondi_unite)
        lignes.append({
            "genre": genre, "mesure": mesure, "regime": reg,
            "annees": f"{g.annee.iloc[0]}-{g.annee.iloc[-1]}", "exclues": ",".join(map(str, exclure)),
            "debut": g.part.iloc[0], "fin": g.part.iloc[-1], "ecart_pt": g.part.iloc[-1] - g.part.iloc[0],
            **{k: v for k, v in t.items()},
            "pente_arrondis_bas": bas, "pente_arrondis_haut": haut,
        })
    return pd.DataFrame(lignes)


def rendement(oc: pd.DataFrame) -> pd.DataFrame:
    """Rendement d'audience = part de la consommation / part de l'offre, par genre et année.

    > 1 : le genre capte plus d'écoute que de temps d'antenne (souvent parce qu'il est diffusé
    aux heures de forte audience). Ce n'est pas une mesure de « demande non satisfaite ».
    """
    w = oc.pivot_table(index=["annee", "regime", "genre"], columns="mesure", values="part").reset_index()
    w["rendement"] = w["conso"] / w["offre"]
    return w[["annee", "regime", "genre", "offre", "conso", "rendement"]]


def rupture(oc: pd.DataFrame, avant: int = 2010, apres: int = 2011) -> pd.DataFrame:
    """Effet du changement de périmètre : variation de chaque genre entre deux années."""
    r = rendement(oc)
    a = r[r.annee == avant].set_index("genre")
    b = r[r.annee == apres].set_index("genre")
    out = pd.DataFrame({
        f"offre_{avant}": a.offre, f"offre_{apres}": b.offre, "offre_ecart_pt": b.offre - a.offre,
        f"conso_{avant}": a.conso, f"conso_{apres}": b.conso, "conso_ecart_pt": b.conso - a.conso,
        f"rendement_{avant}": a.rendement, f"rendement_{apres}": b.rendement,
    })
    out["rendement_ratio"] = out[f"rendement_{apres}"] / out[f"rendement_{avant}"]
    return out.reset_index()


def ina_total(vol: pd.DataFrame) -> pd.DataFrame:
    """Volume quotidien des 5 JT du soir additionnés (somme des moyennes par chaîne)."""
    return (vol.groupby("annee")[["sujets_par_jour", "minutes_par_jour"]].sum()
            .reset_index().rename(columns={"sujets_par_jour": "sujets_par_jour_5_jt",
                                           "minutes_par_jour": "minutes_par_jour_5_jt"}))
