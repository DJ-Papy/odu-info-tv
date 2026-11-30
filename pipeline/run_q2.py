"""Q2 : ce que contiennent les JT du soir (INA, 5 chaînes, 2000-2020).

- Proximité éditoriale : distance de Jensen-Shannon entre les répartitions thématiques
  (en temps d'antenne) de chaque paire de chaînes, année par année.
- Faits divers : part du temps d'antenne et nombre de sujets, par chaîne.
- Pics d'actualité : mois où un thème dépasse nettement son niveau habituel.

Usage : python -m pipeline.run_q2
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from scipy.spatial.distance import jensenshannon

from pipeline import indicateurs as ind
from pipeline import sources as src

SORTIE = src.RACINE / "data" / "clean"


def themes_par(con, grain: str) -> pd.DataFrame:
    """Durée (s) et nombre de sujets par période (« annee » ou « mois »), chaîne et thème."""
    periode = {"annee": "year(jour)::INTEGER", "mois": "date_trunc('month', jour)::DATE"}[grain]
    return con.sql(f"""
        SELECT {periode} AS {grain}, chaine, theme, sum(duree_s) AS duree_s, sum(nb_sujets) AS sujets
        FROM ina GROUP BY ALL
    """).df()


def parts(df: pd.DataFrame, cles: list[str], mesure: str = "duree_s") -> pd.DataFrame:
    """Part de chaque thème dans le total de la période (et de la chaîne si elle est dans les clés)."""
    g = df.groupby(cles + ["theme"])[mesure].sum()
    return (g / g.groupby(level=cles).transform("sum")).rename("part").reset_index()


def proximite(p_annee_chaine: pd.DataFrame) -> pd.DataFrame:
    """Distance de Jensen-Shannon (log base 2, entre 0 = identiques et 1 = sans thème commun)."""
    lignes = []
    for annee, g in p_annee_chaine.groupby("annee"):
        w = g.pivot(index="chaine", columns="theme", values="part").fillna(0)
        for a, b in combinations(sorted(w.index), 2):
            lignes.append({"annee": annee, "chaine_a": a, "chaine_b": b,
                           "distance_js": float(jensenshannon(w.loc[a], w.loc[b], base=2))})
    return pd.DataFrame(lignes)


def pics(p_mois: pd.DataFrame, seuil: float = 4.0) -> pd.DataFrame:
    """Mois où la part d'un thème s'écarte de sa médiane de plus de `seuil` écarts robustes.

    Écart robuste = 1,4826 × écart absolu médian (MAD) : peu sensible aux pics eux-mêmes,
    contrairement à l'écart-type.
    """
    out = []
    for theme, g in p_mois.groupby("theme"):
        med = g.part.median()
        mad = 1.4826 * (g.part - med).abs().median()
        z = (g.part - med) / mad
        out.append(g.assign(mediane=med, z_robuste=z))
    t = pd.concat(out)
    return t[t.z_robuste >= seuil].sort_values("z_robuste", ascending=False)


def main() -> dict[str, pd.DataFrame]:
    SORTIE.mkdir(parents=True, exist_ok=True)
    con = src.charger_ina()
    an = themes_par(con, "annee")
    mois = themes_par(con, "mois")

    p_an = parts(an, ["annee"])
    p_an_ch = parts(an, ["annee", "chaine"])
    p_sujets_an_ch = parts(an, ["annee", "chaine"], "sujets")

    dist = proximite(p_an_ch)
    dist_moy = dist.groupby("annee").distance_js.mean().rename("distance_moyenne").reset_index()
    hors_covid = dist_moy.query("annee <= 2019")
    dist_paires = (dist.query("annee <= 2019").groupby(["chaine_a", "chaine_b"]).distance_js
                   .mean().sort_values().reset_index())

    fd = (p_an_ch.query("theme == 'Faits divers'").rename(columns={"part": "part_duree"})
          .merge(p_sujets_an_ch.query("theme == 'Faits divers'").rename(columns={"part": "part_sujets"}),
                 on=["annee", "chaine", "theme"])
          .merge(an.query("theme == 'Faits divers'")[["annee", "chaine", "sujets"]], on=["annee", "chaine"]))
    tend_fd = pd.DataFrame([
        {"chaine": ch, "periode": "2000-2019", **ind.tendance(g.annee, g.part_duree * 100)}
        for ch, g in fd.query("annee <= 2019").groupby("chaine")
    ])

    p_mois = parts(mois, ["mois"])
    p_mois["mois"] = pd.to_datetime(p_mois["mois"])
    tables = {
        "q2_themes_par_annee": p_an,
        "q2_themes_par_annee_chaine": p_an_ch,
        "q2_distance_js_paires": dist,
        "q2_distance_js_moyenne": dist_moy,
        "q2_distance_js_paires_2000_2019": dist_paires,
        "q2_proximite_tendance": pd.DataFrame([{"periode": "2000-2019", **ind.tendance(
            hors_covid.annee, hors_covid.distance_moyenne)}]),
        "q2_faits_divers": fd,
        "q2_faits_divers_tendances": tend_fd,
        "q2_pics_mensuels": pics(p_mois),
    }
    for nom, t in tables.items():
        t.to_csv(SORTIE / f"{nom}.csv", index=False, float_format="%.5f")
    return tables


if __name__ == "__main__":
    t = main()
    pd.set_option("display.width", 200)
    print(t["q2_distance_js_moyenne"].round(3).to_string(index=False))
    print(t["q2_proximite_tendance"].round(4).to_string(index=False))
    print(t["q2_distance_js_paires_2000_2019"].round(3).to_string(index=False))
    print(t["q2_faits_divers_tendances"].round(3).to_string(index=False))
    print(t["q2_pics_mensuels"].head(25).to_string(index=False))
