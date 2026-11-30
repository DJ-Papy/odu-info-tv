"""Encarts « Comment lire ce graphique », un par graphique de pipeline/figures.py.

Chaque encart explique en une ou deux phrases ce que montre le graphique, puis donne un exemple de
lecture. Les chiffres des exemples sont lus dans data/clean/, comme ceux du texte : si les données
changent, les exemples suivent.
"""

from __future__ import annotations

from pipeline.chiffres import fr, pc
from pipeline.figures import lire

AGES = ["15-17", "18-24", "25-34", "35-49", "50-64", "65+"]


def _age(a: str) -> str:
    return "65 ans et plus" if a == "65+" else f"{a} ans"


def offre_conso_jt() -> str:
    oc = lire("oc_parts").query("genre == 'journaux télévisés'")
    o = oc[oc.mesure == "offre"].set_index("annee").part
    c = oc[oc.mesure == "conso"].set_index("annee").part
    arr = oc[oc.arrondi_unite].annee
    return (
        "Chaque courbe donne, année par année, la part des JT dans le temps de programmes (offre, tirets "
        "orange) et dans le temps passé devant la télévision (consommation, trait bleu). La ligne verticale "
        "sépare deux périmètres de mesure : ne comparez pas les valeurs de part et d'autre. Les ronds vides "
        f"signalent les années que le CNC publie arrondies à l'unité ({arr.min()}-{arr.max()}). "
        f"**Exemple :** en 2010, les JT occupent {fr(o[2010])} % des programmes et {fr(c[2010])} % de "
        f"l'écoute ; la chute de l'offre à {fr(o[2011])} % en 2011 vient de l'ajout des chaînes de la TNT au "
        "calcul, qui gonfle le total des programmes, et non d'un recul des JT."
    )


def minutes_ina(annee: int = 2019) -> str:
    v = lire("ina_volumes_par_chaine").query("annee == @annee").set_index("chaine").minutes_par_jour
    ch = v.idxmax()
    return (
        "Chaque barre totalise, pour une année, les minutes de sujets diffusées en moyenne par soir dans "
        "les JT du soir de cinq chaînes ; chaque couleur correspond à une chaîne. "
        f"**Exemple :** en {annee}, les cinq JT diffusent en tout {fr(v.sum(), 0)} minutes de sujets par "
        f"soir, dont {fr(v[ch], 0)} pour {ch}."
    )


def rendement_genres(annee: int = 2025) -> str:
    r = lire("oc_rendement").query("annee == @annee and genre == 'journaux télévisés'").iloc[0]
    return (
        f"Chaque barre divise la part d'un genre dans l'écoute par sa part dans les programmes, en {annee}. "
        "À 1 (ligne pointillée), un genre est regardé exactement à proportion de sa place dans la grille ; "
        "au-delà, il est plus regardé que diffusé. "
        f"**Exemple :** les JT font {fr(r.offre)} % des programmes et {fr(r.conso)} % de l'écoute, soit un "
        f"rendement de {fr(r.rendement)}. Ce chiffre tient surtout à leur horaire, aux heures de forte "
        "audience : il ne mesure pas une demande insatisfaite."
    )


def themes_heatmap() -> str:
    t = lire("q2_themes_par_annee")
    m = t.loc[t.part.idxmax()]
    autres = t[(t.theme == m.theme) & (t.annee != m.annee)].part.mean()
    return (
        "Chaque ligne est un thème, chaque colonne une année. Plus la case est foncée, plus le thème a "
        "occupé de temps d'antenne dans les JT du soir cette année-là (les thèmes d'une année font 100 %). "
        f"**Exemple :** la case la plus foncée est « {m.theme} » en {int(m.annee)} : {pc(m.part)} du temps "
        f"d'antenne, contre {pc(autres)} en moyenne les autres années."
    )


def distance_chaines() -> str:
    d = lire("q2_distance_js_paires")
    sa = d[(d.chaine_a != "Arte") & (d.chaine_b != "Arte")].groupby("annee").distance_js.mean()
    ar = d[(d.chaine_a == "Arte") | (d.chaine_b == "Arte")].groupby("annee").distance_js.mean()
    a0, a1 = int(sa.index[0]), int(sa.index[-1])
    if abs(sa[a1] - sa[a0]) < 0.01:
        gen = f"reste autour de {fr(sa[a0], 2)} de {a0} à {a1}"
    else:
        gen = f"vaut {fr(sa[a0], 2)} en {a0} et {fr(sa[a1], 2)} en {a1}"
    return (
        "Chaque courbe mesure à quel point les JT de deux chaînes répartissent différemment leur temps entre "
        "les thèmes, en moyenne sur les paires de chaînes : 0 si la répartition est identique, 1 si elles "
        "n'ont aucun thème en commun (distance de Jensen-Shannon). Une courbe qui baisse signalerait des JT "
        f"qui se ressemblent de plus en plus. **Exemple :** entre TF1, France 2, France 3 et M6, la distance "
        f"{gen} ; Arte se tient à part, à {fr(ar[a0], 2)} en {a0} et {fr(ar[a1], 2)} en {a1}."
    )


def faits_divers() -> str:
    fd = lire("q2_faits_divers").pivot(index="annee", columns="chaine", values="part_duree")
    a = int(fd["M6"].idxmax())
    a0 = int(fd.index[0])
    return (
        "Chaque courbe donne la part du temps d'antenne du JT du soir d'une chaîne consacrée aux faits "
        f"divers. **Exemple :** en {a}, année la plus haute pour M6, les faits divers occupent "
        f"{pc(fd.loc[a, 'M6'], 1)} du temps d'antenne de son JT, contre {pc(fd.loc[a, 'TF1'], 1)} pour TF1 "
        f"et {pc(fd.loc[a, 'France 2'], 1)} pour France 2. En {a0}, TF1 en était à {pc(fd.loc[a0, 'TF1'], 1)}."
    )


def q4_modes_vagues() -> str:
    e = lire("q4_ecarts_2023_2025").query("age_commun == 'Ensemble'").set_index("indicateur")
    tv = e.loc["quotidien_television"]
    radio = e.loc["quotidien_radio"]
    radio_sig = "significatif (losange)" if bool(radio.significatif_holm) else "non significatif"
    tv_sig = "significatif" if bool(tv.significatif_holm) else "non significatif"
    return (
        "Pour chaque moyen d'information, le rond vide donne la part des Français qui l'utilisent chaque "
        "jour pour s'informer en 2023, le point plein la même part en 2025. Un losange signale un écart "
        "significatif, même après correction pour comparaisons multiples ; un rond plein, un écart qui peut "
        f"venir du hasard de l'échantillon. **Exemple :** la télévision passe de {pc(tv.p_2023)} à "
        f"{pc(tv.p_2025)}, écart {tv_sig} ; la radio passe de {pc(radio.p_2023)} à {pc(radio.p_2025)}, écart "
        f"{radio_sig}. L'IA conversationnelle n'était pas proposée en 2023."
    )


def q4_par_age() -> str:
    q = lire("q4_quotidien_par_age").query("vague == 2025 and indicateur == 'quotidien_television'")
    q = q.set_index("age")
    jt = lire("q4_jt_regardes_par_age").query("vague == 2025").set_index("age").p
    j, v = "18-24", "65+"
    return (
        "Chaque point donne, pour une tranche d'âge, la part des personnes qui disent s'informer chaque jour "
        "par ce moyen en 2025 ; le trait vertical autour du point indique la marge d'erreur à 95 %. "
        f"**Exemple :** {pc(q.p[j])} des {_age(j)} s'informent chaque jour par la télévision (entre "
        f"{pc(q.ic_bas[j])} et {pc(q.ic_haut[j])} compte tenu de la marge d'erreur), contre {pc(q.p[v])} des "
        f"{_age(v)}. La courbe verte porte sur les personnes intéressées par l'information : {pc(jt[j])} des "
        f"{_age(j)} de ce groupe regardent régulièrement un JT national."
    )


def q4_prefere_age() -> str:
    p = lire("q4_mode_prefere_par_age").query("vague == 2025")
    w = p[p.indicateur.str.startswith("famille=")].pivot(index="age", columns="indicateur", values="p")
    rs, tv = "famille=Réseaux sociaux, plateformes, IA", "famille=TV, radio, presse"
    j, v = "18-24", "65+"
    return (
        "Chaque barre répartit une tranche d'âge selon le moyen d'information qu'elle préfère, en 2025 ; "
        f"les trois couleurs font 100 %. **Exemple :** chez les {_age(j)}, {pc(w.loc[j, rs])} préfèrent les "
        f"réseaux sociaux, les plateformes vidéo ou l'IA, et {pc(w.loc[j, tv])} la télévision, la radio ou la "
        f"presse ; chez les {_age(v)}, ces derniers sont préférés par {pc(w.loc[v, tv])}."
    )


ENCARTS = {f.__name__: f for f in [offre_conso_jt, minutes_ina, rendement_genres, themes_heatmap,
                                    distance_chaines, faits_divers, q4_modes_vagues, q4_par_age,
                                    q4_prefere_age]}


def texte(nom: str) -> str:
    """Texte de l'encart du graphique `nom` (nom de la fonction de pipeline/figures.py)."""
    return ENCARTS[nom]()


def encart(nom: str) -> str:
    """Encart en Markdown (bloc Quarto), à afficher avec `#| output: asis` ou IPython Markdown."""
    return f"\n::: {{.comment-lire}}\n**Comment lire ce graphique.** {texte(nom)}\n:::\n"
