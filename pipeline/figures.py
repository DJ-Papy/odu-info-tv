"""Figures communes au rapport et au tableau de bord (lues dans data/clean/, jamais recalculées ici)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

from pipeline.sources import RACINE

CLEAN = RACINE / "data" / "clean"
BLEU, ORANGE, VERT, GRIS, ROSE, JAUNE = "#000091", "#eb6834", "#1baf7a", "#666666", "#e87ba4", "#eda100"
# BLEU = bleu de la charte de la v1 ; les autres teintes gardent la palette contrôlée de la v2.
CHAINES = {"TF1": BLEU, "France 2": ORANGE, "France 3": VERT, "M6": JAUNE, "Arte": ROSE}
LIBELLES_MODES = {
    "television": "Télévision", "radio": "Radio, podcasts", "presse": "Journaux, magazines",
    "reseaux_sociaux": "Réseaux sociaux", "moteur_recherche": "Moteur de recherche",
    "portail": "Portail d'actualité", "plateformes_video": "Plateformes vidéo",
    "pure_player": "Médias uniquement en ligne", "ia_conversationnelle": "IA conversationnelle",
}

pio.templates["odu"] = go.layout.Template(layout=go.Layout(
    font=dict(family="Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif", size=13, color="#161616"),
    paper_bgcolor="white", plot_bgcolor="white", separators=", ",
    xaxis=dict(showgrid=False, linecolor="#cecece", ticks="outside", tickcolor="#cecece"),
    yaxis=dict(gridcolor="#ececec", zeroline=False),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
    margin=dict(l=65, r=20, t=40, b=45), hoverlabel=dict(font_size=12, font_family="Archivo, system-ui, sans-serif"),
))
pio.templates.default = "odu"
pio.renderers["notebook"].config = {"displayModeBar": False, "responsive": True}


def legende_fixe(fig: go.Figure) -> go.Figure:
    """Largeur fixe des entrées de légende.

    Plotly calcule normalement l'écart entre les entrées en mesurant le texte ; dans le tableau de
    bord Quarto, cette mesure échoue et les entrées se chevauchent. Une largeur fixe l'évite.
    """
    noms = [t.name for t in fig.data if t.name and t.showlegend is not False]
    if noms:
        fig.update_layout(legend=dict(entrywidthmode="pixels", entrywidth=int(7 * max(map(len, noms)) + 40)))
    return fig


def lire(nom: str) -> pd.DataFrame:
    return pd.read_csv(CLEAN / f"{nom}.csv")


def _rupture(fig: go.Figure, x: float, texte_g: str, texte_d: str) -> None:
    fig.add_vline(x=x, line=dict(color=GRIS, dash="dot", width=1))
    fig.add_annotation(x=x, y=0.99, yref="paper", text=f"{texte_g}  |  {texte_d}", showarrow=False,
                       yanchor="top", bgcolor="rgba(255,255,255,0.85)", font=dict(size=11, color=GRIS))


# --- Q1 / Q3 -----------------------------------------------------------------

def offre_conso_jt() -> go.Figure:
    oc = lire("oc_parts").query("genre == 'journaux télévisés'")
    fig = go.Figure()
    for mesure, nom, couleur, tiret in [("conso", "Part de la consommation", BLEU, "solid"),
                                        ("offre", "Part de l'offre", ORANGE, "dash")]:
        d = oc[oc.mesure == mesure]
        for i, (_, g) in enumerate(d.groupby("regime", sort=False)):
            fig.add_scatter(x=g.annee, y=g.part, name=nom, legendgroup=nom, showlegend=i == 0,
                            mode="lines+markers", line=dict(color=couleur, dash=tiret, width=2),
                            marker=dict(size=[7 if r else 0 for r in g.arrondi_unite], color="white",
                                        line=dict(color=couleur, width=1.5)),
                            customdata=g.arrondi_unite.map({True: " (arrondi à l'unité)", False: ""}),
                            hovertemplate="%{x} : %{y:.1f} %%%{customdata}<extra>" + nom + "</extra>")
    _rupture(fig, 2010.5, "6 chaînes historiques", "chaînes de la TNT")
    fig.update_yaxes(title="% du temps", range=[0, oc.part.max() * 1.3])  # place pour l'annotation
    fig.update_layout(height=380)
    return legende_fixe(fig)


def minutes_ina() -> go.Figure:
    v = lire("ina_volumes_par_chaine")
    fig = go.Figure()
    for ch, couleur in CHAINES.items():
        g = v[v.chaine == ch]
        fig.add_bar(x=g.annee, y=g.minutes_par_jour, name=ch, marker_color=couleur,
                    hovertemplate="%{x} : %{y:.1f} min<extra>" + ch + "</extra>")
    fig.update_layout(barmode="stack", height=380, yaxis_title="minutes de sujets par jour")
    return legende_fixe(fig)


def rendement_genres(annee: int = 2025) -> go.Figure:
    r = lire("oc_rendement").query("annee == @annee").sort_values("rendement")
    couleurs = [BLEU if g == "journaux télévisés" else "#c5c5ea" for g in r.genre]
    fig = go.Figure(go.Bar(x=r.rendement, y=r.genre, orientation="h", marker_color=couleurs,
                           hovertemplate="%{y} : %{x:.2f}<extra></extra>"))
    fig.add_vline(x=1, line=dict(color=GRIS, dash="dot"))
    fig.update_layout(height=380, xaxis_title=f"part de l'écoute ÷ part de l'offre ({annee})",
                      margin=dict(l=200, t=20, b=60),
                      yaxis=dict(automargin=True, dtick=1, tickfont=dict(size=11),  # une étiquette par genre
                                 tickmode="array", tickvals=list(r.genre),
                                 ticktext=[f"<b>{g}</b>" if g == "journaux télévisés" else g for g in r.genre]))
    return legende_fixe(fig)


# --- Q2 -------------------------------------------------------------------------

def themes_heatmap() -> go.Figure:
    p = lire("q2_themes_par_annee").pivot(index="theme", columns="annee", values="part") * 100
    p = p.loc[p.mean(axis=1).sort_values().index]
    fig = go.Figure(go.Heatmap(z=p.values, x=p.columns, y=p.index, colorscale="Blues", zmin=0,
                               colorbar=dict(title="%"),
                               hovertemplate="%{y}, %{x} : %{z:.1f} %%<extra></extra>"))
    fig.update_layout(height=470, margin=dict(l=180),
                      yaxis=dict(automargin=True, tickmode="array", tickvals=list(p.index)))  # une étiquette par thème
    return legende_fixe(fig)


def distance_chaines() -> go.Figure:
    d = lire("q2_distance_js_paires")
    sans_arte = d[(d.chaine_a != "Arte") & (d.chaine_b != "Arte")].groupby("annee").distance_js.mean()
    arte = d[(d.chaine_a == "Arte") | (d.chaine_b == "Arte")].groupby("annee").distance_js.mean()
    fig = go.Figure()
    fig.add_scatter(x=sans_arte.index, y=sans_arte, name="Entre TF1, France 2, France 3 et M6",
                    line=dict(color=BLEU, width=2), hovertemplate="%{x} : %{y:.2f}<extra></extra>")
    fig.add_scatter(x=arte.index, y=arte, name="Arte face aux quatre autres",
                    line=dict(color=ROSE, width=2, dash="dash"), hovertemplate="%{x} : %{y:.2f}<extra></extra>")
    fig.update_yaxes(title="distance (0 = identiques)", range=[0, 0.5])
    fig.update_layout(height=360)
    return legende_fixe(fig)


def faits_divers() -> go.Figure:
    fd = lire("q2_faits_divers")
    fig = go.Figure()
    for ch, tiret in [("TF1", "solid"), ("France 2", "dash"), ("M6", "dot")]:
        g = fd[fd.chaine == ch]
        fig.add_scatter(x=g.annee, y=g.part_duree * 100, name=ch,
                        line=dict(color=CHAINES[ch] if ch != "M6" else GRIS, dash=tiret, width=2),
                        hovertemplate="%{x} : %{y:.1f} %%<extra>" + ch + "</extra>")
    fig.update_yaxes(title="% du temps d'antenne", rangemode="tozero")
    fig.update_layout(height=360)
    return legende_fixe(fig)


def pics(n: int = 12) -> pd.DataFrame:
    p = lire("q2_pics_mensuels")
    p["mois"] = pd.to_datetime(p["mois"])
    # un seul mois par thème et par année, pour éviter que 2020 occupe tout le tableau
    p = p.assign(annee=p.mois.dt.year).sort_values("z_robuste", ascending=False)
    p = p.drop_duplicates(subset=["annee", "theme"]).head(n)
    return pd.DataFrame({
        "Mois": p.mois.dt.strftime("%m/%Y"), "Thème": p.theme,
        "Part du temps d'antenne": (p.part * 100).round(0).astype(int).astype(str) + " %",
        "Niveau habituel": (p.mediane * 100).round(1).astype(str).str.replace(".", ",") + " %",
    })


# --- Q4 -------------------------------------------------------------------------

def q4_par_age() -> go.Figure:
    q = lire("q4_quotidien_par_age").query("vague == 2025")
    jt = lire("q4_jt_regardes_par_age").query("vague == 2025")
    ordre = ["15-17", "18-24", "25-34", "35-49", "50-64", "65+"]
    fig = go.Figure()
    for ind, nom, couleur in [("quotidien_television", "Télévision, chaque jour", BLEU),
                              ("quotidien_reseaux_sociaux", "Réseaux sociaux, chaque jour", ORANGE)]:
        g = q[q.indicateur == ind].set_index("age").loc[ordre]
        fig.add_scatter(x=ordre, y=g.p * 100, name=nom, line=dict(color=couleur, width=2), mode="lines+markers",
                        error_y=dict(type="data", symmetric=False, array=(g.ic_haut - g.p) * 100,
                                     arrayminus=(g.p - g.ic_bas) * 100, color=couleur, thickness=1),
                        hovertemplate="%{x} : %{y:.0f} %%<extra></extra>")
    g = jt.set_index("age").loc[ordre]
    fig.add_scatter(x=ordre, y=g.p * 100, name="JT national régulier*",
                    line=dict(color=VERT, width=2, dash="dash"), mode="lines+markers",
                    marker=dict(symbol="diamond"), hovertemplate="%{x} : %{y:.0f} %%<extra></extra>")
    fig.update_yaxes(title="%", range=[0, 100])
    fig.update_xaxes(title="âge")
    fig.add_annotation(text="* parmi les personnes intéressées par l'information générale (87 %)",
                       xref="paper", yref="paper", x=0.5, y=0, yshift=-68, showarrow=False,
                       font=dict(size=11, color=GRIS), xanchor="center", yanchor="top")
    fig.update_layout(height=450, margin=dict(b=105))
    return legende_fixe(fig)


def q4_modes_vagues() -> go.Figure:
    f = lire("q4_frequence_par_mode")
    f = f[f.indicateur.str.startswith("quotidien_")].assign(mode=lambda x: x.indicateur.str[10:])
    e = lire("q4_ecarts_2023_2025").query("age_commun == 'Ensemble'").assign(mode=lambda x: x.indicateur.str[10:])
    w = f.pivot(index="mode", columns="vague", values="p").mul(100).sort_values(2025)
    fig = go.Figure()
    for mode, ligne in w.iterrows():
        if pd.notna(ligne[2023]):
            fig.add_shape(type="line", x0=ligne[2023], x1=ligne[2025], y0=LIBELLES_MODES[mode],
                          y1=LIBELLES_MODES[mode], line=dict(color="#c3c2b7", width=2))
    sig = e.set_index("mode").significatif_holm.reindex(w.index).fillna(False)
    fig.add_scatter(x=w[2023], y=[LIBELLES_MODES[m] for m in w.index], mode="markers", name="2023 (hiver)",
                    marker=dict(color="white", size=10, line=dict(color=BLEU, width=2)),
                    hovertemplate="%{y} : %{x:.0f} %%<extra>2023</extra>")
    fig.add_scatter(x=w[2025], y=[LIBELLES_MODES[m] for m in w.index], mode="markers", name="2025 (été)",
                    marker=dict(color=BLEU, size=10, symbol=["diamond" if s else "circle" for s in sig]),
                    hovertemplate="%{y} : %{x:.0f} %%<extra>2025</extra>")
    fig.update_xaxes(title="% qui s'informent chaque jour par ce moyen", range=[0, 75])
    fig.update_layout(height=420, margin=dict(l=200, b=60), yaxis=dict(automargin=True))
    return legende_fixe(fig)


def q4_prefere_age() -> go.Figure:
    p = lire("q4_mode_prefere_par_age").query("vague == 2025")
    ordre = ["15-17", "18-24", "25-34", "35-49", "50-64", "65+"]
    fig = go.Figure()
    for fam, couleur in [("TV, radio, presse", BLEU), ("Autres sources en ligne", "#c5c5ea"),
                         ("Réseaux sociaux, plateformes, IA", ORANGE)]:
        g = p[p.indicateur == f"famille={fam}"].set_index("age").loc[ordre]
        fig.add_bar(x=ordre, y=g.p * 100, name=fam, marker_color=couleur,
                    hovertemplate="%{x} : %{y:.0f} %%<extra>" + fam + "</extra>")
    fig.update_layout(barmode="stack", height=380, yaxis=dict(title="% (moyen d'information préféré)", range=[0, 100]),
                      xaxis_title="âge")
    return legende_fixe(fig)
