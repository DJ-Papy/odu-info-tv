"""Chiffres cités dans le rapport et le tableau de bord, tous lus dans data/clean/.

Aucun chiffre du texte n'est saisi à la main : si les données changent, le texte suit.
"""

from __future__ import annotations

import pandas as pd

from pipeline.figures import lire


def fr(x: float, d: int = 1) -> str:
    """Nombre au format français (virgule décimale)."""
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def pc(x: float, d: int = 0) -> str:
    """Proportion (0-1) en pourcentage français."""
    return fr(100 * x, d) + " %"


def mmss(minutes: float) -> str:
    """Durée en minutes décimales → « 1 min 27 s »."""
    m, s = divmod(round(minutes * 60), 60)
    return f"{m} min {s:02d} s"


def calculer() -> dict:
    C: dict = {}
    oc = lire("oc_parts").query("genre == 'journaux télévisés'")
    o = oc[oc.mesure == "offre"].set_index("annee").part
    c = oc[oc.mesure == "conso"].set_index("annee").part
    C.update(offre_1998=o[1998], offre_2010=o[2010], offre_2011=o[2011], offre_fin=o.iloc[-1],
             annee_fin=int(o.index[-1]), conso_1998=c[1998], conso_2010=c[2010], conso_2011=c[2011],
             conso_2017=c[2017], conso_fin=c.iloc[-1], conso_2018_fin=c.loc[2018:].mean(),
             saut_offre=o[2011] - o[2010])
    t = lire("jt_tendances_par_regime").query("exclues != exclues")  # sans exclusion (NaN)
    for _, r in t.iterrows():
        k = f"{r.mesure}_{'R1' if r.regime.startswith('R1') else 'R2'}"
        C[f"pente_{k}"], C[f"ic_bas_{k}"], C[f"ic_haut_{k}"] = r.pente, r.ic95_bas, r.ic95_haut

    v = lire("ina_volumes_5_jt").set_index("annee")
    C["ina_min_debut"] = v.loc[2000:2002, "minutes_par_jour_5_jt"].mean()
    C["ina_min_fin"] = v.loc[2017:2019, "minutes_par_jour_5_jt"].mean()
    C["ina_suj_debut"] = v.loc[2000:2002, "sujets_par_jour_5_jt"].mean()
    C["ina_suj_fin"] = v.loc[2017:2019, "sujets_par_jour_5_jt"].mean()
    C["ina_duree_sujet_debut"] = C["ina_min_debut"] / C["ina_suj_debut"]
    C["ina_duree_sujet_fin"] = C["ina_min_fin"] / C["ina_suj_fin"]
    ti = lire("ina_tendances").set_index("serie").loc["minutes_par_jour_5_jt"]
    C.update(ina_pente=ti.pente, ina_ic_bas=ti.ic95_bas, ina_ic_haut=ti.ic95_haut)
    ch = lire("ina_volumes_par_chaine").pivot(index="annee", columns="chaine", values="minutes_par_jour")
    C["ina_ecart_chaine"] = (ch.loc[2017:2019].mean() - ch.loc[2000:2002].mean()).to_dict()

    r = lire("oc_rendement").query("genre in ['journaux télévisés', 'sport', 'jeux']")
    rr = r.pivot(index="annee", columns="genre", values="rendement")
    C.update(rdt_jt_2010=rr.loc[2010, "journaux télévisés"], rdt_jt_2011=rr.loc[2011, "journaux télévisés"],
             rdt_jt_fin=rr["journaux télévisés"].iloc[-1], rdt_sport_fin=rr["sport"].iloc[-1],
             rdt_jeux_fin=rr["jeux"].iloc[-1])
    C["rdt_ratio_rupture"] = C["rdt_jt_2011"] / C["rdt_jt_2010"]

    dm = lire("q2_distance_js_moyenne").set_index("annee").distance_moyenne
    C.update(js_debut=dm.loc[2000:2002].mean(), js_fin=dm.loc[2017:2019].mean())
    tp = lire("q2_proximite_tendance").iloc[0]
    C.update(js_pente=tp.pente, js_ic_bas=tp.ic95_bas, js_ic_haut=tp.ic95_haut)
    paires = lire("q2_distance_js_paires_2000_2019")
    C["js_f2_f3"] = paires.query("chaine_a == 'France 2' and chaine_b == 'France 3'").distance_js.item()
    C["js_f2_tf1"] = paires.query("chaine_a == 'France 2' and chaine_b == 'TF1'").distance_js.item()
    arte = paires[(paires.chaine_a == "Arte") | (paires.chaine_b == "Arte")].distance_js
    C.update(js_arte_min=arte.min(), js_arte_max=arte.max())
    fd = lire("q2_faits_divers").pivot(index="annee", columns="chaine", values="part_duree")
    C["fd"] = fd
    s = lire("q2_faits_divers").groupby("annee").sujets.sum()
    C["fd_sujets_2003_2012"] = s[2012] / s[2003] - 1

    f = lire("q4_frequence_par_mode").set_index(["vague", "indicateur"]).p
    C.update(tv_q_2023=f[(2023, "quotidien_television")], tv_q_2025=f[(2025, "quotidien_television")],
             rs_q_2025=f[(2025, "quotidien_reseaux_sociaux")], radio_q_2023=f[(2023, "quotidien_radio")],
             radio_q_2025=f[(2025, "quotidien_radio")])
    a = lire("q4_quotidien_par_age").query("vague == 2025").set_index(["indicateur", "age"]).p
    C.update(tv_1524=(a[("quotidien_television", "15-17")], a[("quotidien_television", "18-24")]),
             tv_65=a[("quotidien_television", "65+")],
             rs_1524=(a[("quotidien_reseaux_sociaux", "15-17")], a[("quotidien_reseaux_sociaux", "18-24")]),
             rs_65=a[("quotidien_reseaux_sociaux", "65+")])
    p = lire("q4_mode_prefere").set_index(["vague", "age_commun", "indicateur"]).p
    C.update(pref_tv_2023=p[(2023, "Ensemble", "mode=television")], pref_tv_2025=p[(2025, "Ensemble", "mode=television")],
             pref_trad_2023=p[(2023, "Ensemble", "famille=TV, radio, presse")],
             pref_trad_2025=p[(2025, "Ensemble", "famille=TV, radio, presse")],
             pref_rs_1524_2023=p[(2023, "15-24", "famille=Réseaux sociaux, plateformes, IA")],
             pref_rs_1524_2025=p[(2025, "15-24", "famille=Réseaux sociaux, plateformes, IA")],
             pref_trad_1524_2025=p[(2025, "15-24", "famille=TV, radio, presse")])
    j = lire("q4_jt_regardes").set_index(["vague", "age_commun", "indicateur"]).p
    C.update(jt_2023=j[(2023, "Ensemble", "jt_national")], jt_2025=j[(2025, "Ensemble", "jt_national")],
             jt_1524_2023=j[(2023, "15-24", "jt_national")], jt_1524_2025=j[(2025, "15-24", "jt_national")])
    return C
