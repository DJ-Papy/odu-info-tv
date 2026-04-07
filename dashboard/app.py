"""
═══════════════════════════════════════════════════════════════════════════════
 Projet ODU Saison 4 — « La grande inversion »
 Dashboard interactif : l'écart offre/demande dans l'information télévisée
═══════════════════════════════════════════════════════════════════════════════
 Auteur  : Florian PRIVAT
 Date    : Février 2026
 Licence : Licence Ouverte Etalab 2.0
 Stack   : Python 3.10+ / Dash 2.x / Plotly 5.x / pandas 2.x

 Pour lancer :
   pip install dash pandas plotly openpyxl xlrd
   python app.py
   → Ouvrir http://localhost:8050
═══════════════════════════════════════════════════════════════════════════════
"""

import os
import re
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from dash import Dash, dcc, html, callback, Input, Output

# ═════════════════════════════════════════════════════════════════════════════
# SECTION 1 — CONFIGURATION
# ═════════════════════════════════════════════════════════════════════════════

# Adapter ces chemins à ton arborescence
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")

FICHIER_INA = os.path.join(DATA_DIR, "ina-barometre-jt-tv-donnees-quotidiennes-2000-2020-nbre-sujets-durees-202410.csv")
FICHIER_AUDIENCE = os.path.join(DATA_DIR, "Audience de la télévision.xlsx")
FICHIER_FINANCEMENT = os.path.join(DATA_DIR, "Financement de la télévision.xls")

# Palette institutionnelle
COLORS = {
    "jt": "#C62828",
    "magazines": "#1565C0",
    "fiction": "#6A1B9A",
    "films": "#E65100",
    "jeux": "#2E7D32",
    "sport": "#00838F",
    "pub": "#78909C",
    "varietes": "#AD1457",
    "jeunesse": "#F9A825",
    "autres": "#BDBDBD",
    # Thèmes INA
    "International": "#1565C0",
    "Société": "#6A1B9A",
    "Politique France": "#C62828",
    "Economie": "#E65100",
    "Santé": "#2E7D32",
    "Culture-loisirs": "#00838F",
    "Sport": "#0277BD",
    "Catastrophes": "#D84315",
    "Environnement": "#558B2F",
    "Faits divers": "#4E342E",
    "Justice": "#37474F",
    "Education": "#F9A825",
    "Sciences et techniques": "#6D4C41",
    "Histoire-hommages": "#78909C",
    # Chaînes info
    "BFMTV": "#C62828",
    "CNews": "#1565C0",
    "LCI": "#E65100",
    "Franceinfo": "#2E7D32",
}

GENRE_COLOR_MAP = {
    "journaux télévisés": COLORS["jt"],
    "magazines et documentaires": COLORS["magazines"],
    "fictions TV": COLORS["fiction"],
    "films": COLORS["films"],
    "jeux": COLORS["jeux"],
    "sport": COLORS["sport"],
    "publicité": COLORS["pub"],
    "variétés": COLORS["varietes"],
    "émissions pour la jeunesse": COLORS["jeunesse"],
    "autres": COLORS["autres"],
}


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 2 — CHARGEMENT ET NETTOYAGE DES DONNÉES
# ═════════════════════════════════════════════════════════════════════════════

def charger_ina(filepath):
    """
    Charge et nettoie le CSV INA Baromètre JT TV.

    Le fichier n'a PAS d'en-tête (header=None).
    Encodage : Latin-1 (ISO 8859-1).
    Séparateur : point-virgule (;).
    La colonne 3 (index 2) est toujours vide → à supprimer.

    Retourne un DataFrame avec les colonnes :
        date (datetime), chaine (category), theme (category),
        nb_sujets (int32), duree_sec (int32), annee (int), mois (int)
    """
    print("📁 Chargement INA CSV...")

    df = pd.read_csv(
        filepath,
        encoding="latin-1",
        sep=";",
        header=None,
        names=["date", "chaine", "col_vide", "theme", "nb_sujets", "duree_sec"],
    )

    # Suppression de la colonne vide
    df = df.drop("col_vide", axis=1)

    # Conversion de la date (format dd/mm/yyyy)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y")

    # Dimensions temporelles
    df["annee"] = df["date"].dt.year
    df["mois"] = df["date"].dt.month

    # Typage optimisé
    df["nb_sujets"] = df["nb_sujets"].astype("int32")
    df["duree_sec"] = df["duree_sec"].astype("int32")
    df["chaine"] = df["chaine"].astype("category")
    df["theme"] = df["theme"].astype("category")

    # Vérifications
    assert df["nb_sujets"].min() >= 0, "nb_sujets négatif"
    assert df["duree_sec"].min() >= 0, "duree_sec négatif"
    assert df["chaine"].nunique() == 5, f"Chaînes: attendu 5, trouvé {df['chaine'].nunique()}"
    assert df["theme"].nunique() == 14, f"Thèmes: attendu 14, trouvé {df['theme'].nunique()}"

    print(f"   ✅ {len(df):,} lignes | {df['date'].min().date()} → {df['date'].max().date()}")
    print(f"   Chaînes: {sorted(df['chaine'].unique())}")
    print(f"   Thèmes: {df['theme'].nunique()}")

    return df


def charger_offre_conso(filepath):
    """
    Charge l'onglet O&C du fichier Audience TV.

    Structure du fichier Excel :
        - Ligne 6 (index 6) : années (1998 → 2024)
        - Lignes 7–16 : OFFRE par genre (% de la grille)
        - Lignes 22–31 : CONSOMMATION par genre (% du temps d'écoute)

    ⚠️ Ces indices de lignes peuvent varier si le fichier est modifié.
    Toujours vérifier visuellement avant de modifier.

    Retourne (df_offre, df_conso) : deux DataFrames avec
        index = années, colonnes = genres, valeurs = pourcentages.
    """
    print("📁 Chargement Audience TV (O&C)...")

    df_raw = pd.read_excel(filepath, sheet_name="O&C", header=None)

    # Extraction des années
    years = [int(x) for x in df_raw.iloc[6, 1:28].dropna().tolist()]

    # Extraction de l'OFFRE
    offre = {}
    for idx in range(7, 17):
        genre = str(df_raw.iloc[idx, 0]).strip()
        if genre and genre != "nan":
            values = pd.to_numeric(df_raw.iloc[idx, 1:28], errors="coerce").tolist()
            offre[genre] = values

    df_offre = pd.DataFrame(offre, index=years)
    df_offre.index.name = "annee"

    # Extraction de la CONSOMMATION
    conso = {}
    for idx in range(22, 32):
        genre = str(df_raw.iloc[idx, 0]).strip()
        if genre and genre != "nan":
            values = pd.to_numeric(df_raw.iloc[idx, 1:28], errors="coerce").tolist()
            conso[genre] = values

    df_conso = pd.DataFrame(conso, index=years)
    df_conso.index.name = "annee"

    print(f"   ✅ Offre: {df_offre.shape[0]} années × {df_offre.shape[1]} genres")
    print(f"   ✅ Conso: {df_conso.shape[0]} années × {df_conso.shape[1]} genres")
    print(f"   Période: {years[0]} → {years[-1]}")

    return df_offre, df_conso


def charger_parts_audience(filepath):
    """
    Charge l'onglet PartdAudience du fichier Audience TV.

    Extrait les parts d'audience des chaînes d'info continue :
    BFMTV, CNews, LCI, Franceinfo.
    Aussi TF1, France 2 pour contexte.

    Retourne un DataFrame avec index = années, colonnes = chaînes.
    """
    print("📁 Chargement Parts d'audience...")

    df_raw = pd.read_excel(filepath, sheet_name="PartdAudience", header=None)

    # Ligne 6 = noms des chaînes
    headers = df_raw.iloc[6].tolist()

    # Trouver les colonnes des chaînes d'intérêt
    chaines_cibles = ["BFMTV", "CNews", "LCI", "Franceinfo", "TF1", "France 2"]
    col_map = {}
    for i, h in enumerate(headers):
        if h in chaines_cibles:
            col_map[h] = i

    # Extraire les données
    result = {}
    for chaine, col_idx in col_map.items():
        data = {}
        for row in range(7, 45):  # lignes de données
            year_val = df_raw.iloc[row, 0]
            cell_val = df_raw.iloc[row, col_idx]
            try:
                year = int(year_val)
                val = float(cell_val)
                data[year] = val
            except (ValueError, TypeError):
                continue
        result[chaine] = data

    df_pa = pd.DataFrame(result)
    df_pa.index.name = "annee"

    print(f"   ✅ {len(df_pa)} années × {len(df_pa.columns)} chaînes")

    return df_pa


def charger_financement(filepath):
    """
    Charge les recettes publicitaires TV depuis le fichier Financement.

    ⚠️ Format ancien .xls — nécessite xlrd.

    Retourne un dict {année: montant_M€}.
    """
    print("📁 Chargement Financement TV...")

    try:
        df_raw = pd.read_excel(filepath, sheet_name="publicité", header=None)
    except Exception as e:
        print(f"   ⚠️ Erreur lecture .xls : {e}")
        print("   → Utilisation des données codées en dur (source IREP)")
        return {
            2000: 3046, 2001: 2866, 2002: 2921, 2003: 3008, 2004: 3267,
            2005: 3313, 2006: 3495, 2007: 3617, 2008: 3476, 2009: 3094,
            2010: 3441, 2011: 3496, 2012: 3337, 2013: 3219, 2014: 3222,
            2015: 3242, 2016: 3254, 2017: 3286, 2018: 3425, 2019: 3403,
            2020: 3027,
        }

    pub = {}
    for idx in range(7, 28):
        row = df_raw.iloc[idx].dropna().tolist()
        if len(row) >= 2:
            try:
                pub[int(row[0])] = int(row[1])
            except (ValueError, TypeError):
                continue

    print(f"   ✅ {len(pub)} années ({min(pub.keys())}–{max(pub.keys())})")
    return pub


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 3 — CALCUL DES INDICATEURS
# ═════════════════════════════════════════════════════════════════════════════

def calculer_ecart_offre_demande(df_offre, df_conso):
    """
    Calcule l'écart offre/demande (EOD) pour chaque genre et année.

    EOD(genre, année) = Consommation(%) - Offre(%)

    EOD > 0 → demande excédentaire (les gens en veulent plus)
    EOD < 0 → suroffre (les chaînes en proposent trop)

    Retourne un DataFrame (années × genres).
    """
    # Aligner les colonnes (les noms doivent correspondre)
    colonnes_communes = df_offre.columns.intersection(df_conso.columns)
    df_ecart = df_conso[colonnes_communes] - df_offre[colonnes_communes]
    return df_ecart.round(1)


def calculer_ratio_surperformance(df_offre, df_conso):
    """
    Calcule le ratio de surperformance (RS) pour chaque genre.

    RS(genre, année) = Consommation(%) / Offre(%)

    RS > 1 → le genre surperforme
    RS = 1 → équilibre
    RS < 1 → le genre sous-performe
    """
    colonnes_communes = df_offre.columns.intersection(df_conso.columns)
    df_ratio = df_conso[colonnes_communes] / df_offre[colonnes_communes].replace(0, np.nan)
    return df_ratio.round(2)


def calculer_parts_thematiques_ina(df_ina, par_chaine=False):
    """
    Calcule la part de chaque thème dans les JT par année.

    Part(thème, année) = nb_sujets(thème) / nb_sujets(total) × 100

    Si par_chaine=True, retourne un dict {chaîne: DataFrame}.
    Sinon retourne un DataFrame (années × thèmes).
    """
    if par_chaine:
        result = {}
        for chaine in df_ina["chaine"].unique():
            ch_data = df_ina[df_ina["chaine"] == chaine]
            pivot = ch_data.groupby(["annee", "theme"])["nb_sujets"].sum().unstack(fill_value=0)
            pct = pivot.div(pivot.sum(axis=1), axis=0) * 100
            result[chaine] = pct.round(1)
        return result
    else:
        pivot = df_ina.groupby(["annee", "theme"])["nb_sujets"].sum().unstack(fill_value=0)
        pct = pivot.div(pivot.sum(axis=1), axis=0) * 100
        return pct.round(1)


def calculer_duree_moyenne_sujet(df_ina):
    """
    Calcule la durée moyenne par sujet de JT, par année.

    Retourne une Series (index = année, values = secondes).
    """
    grouped = df_ina.groupby("annee").agg(
        total_duree=("duree_sec", "sum"),
        total_sujets=("nb_sujets", "sum"),
    )
    return (grouped["total_duree"] / grouped["total_sujets"]).round(1)


def calculer_audience_info_continue(df_pa):
    """
    Calcule l'audience cumulée des chaînes d'info en continu.

    Chaînes : BFMTV + CNews + LCI + Franceinfo
    NaN = chaîne pas encore mesurée → traité comme 0.
    """
    chaines_info = ["BFMTV", "CNews", "LCI", "Franceinfo"]
    cols_dispo = [c for c in chaines_info if c in df_pa.columns]
    return df_pa[cols_dispo].fillna(0).sum(axis=1).round(1)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 4 — CHARGEMENT EFFECTIF DES DONNÉES
# ═════════════════════════════════════════════════════════════════════════════

print("=" * 70)
print("  ODU S4 — Chargement des données")
print("=" * 70)

# Vérifier que les fichiers existent, sinon proposer un mode démo
MODE_DEMO = False

if not os.path.exists(FICHIER_INA):
    print(f"\n⚠️  Fichier INA introuvable : {FICHIER_INA}")
    print("   Vérifier le chemin dans DATA_DIR ou placer les fichiers dans data/raw/")
    print("   → Passage en MODE DÉMO avec données réduites intégrées.\n")
    MODE_DEMO = True

if MODE_DEMO:
    # ─── Données de démonstration intégrées ───
    # Extraites des fichiers réels, suffisantes pour faire tourner le dashboard

    YEARS_OC = list(range(1998, 2025))

    offre_data = {
        "journaux télévisés": [5.7,5.4,5.6,6.0,5.7,6.0,6.0,6.2,5.9,5.8,5.5,5.6,5.2,2.3,2.3,2.1,1.5,2.3,2.3,2.2,2.0,2.0,2.0,2.0,2.1,2.1,2.2],
        "magazines et documentaires": [27.0,29.8,31.5,32.6,33.8,33.2,31.0,31.4,30.8,31.0,32.4,33.3,36.3,29.6,30.8,30.5,32.3,32.3,34.7,35.5,36.0,36.0,37.0,37.0,38.0,39.0,39.2],
        "fictions TV": [21.9,21.5,20.5,20.6,18.7,17.9,17.7,19.3,18.9,18.7,18.8,18.1,16.3,25.5,25.6,23.0,24.9,24.6,24.2,23.2,21.0,21.0,21.0,19.0,21.0,20.0,19.3],
        "films": [5.5,5.2,5.0,4.8,4.9,4.8,4.8,4.8,4.6,4.6,4.6,4.7,4.3,4.2,4.2,4.0,3.8,3.8,3.5,3.4,3.0,3.0,3.0,3.0,3.2,3.2,3.8],
        "jeux": [4.8,4.0,3.8,4.7,5.8,7.1,7.1,6.0,6.2,7.2,8.0,8.2,8.1,3.8,3.8,4.1,3.5,4.7,3.5,3.3,3.0,3.0,3.0,3.0,3.3,4.0,4.0],
        "sport": [4.2,3.2,3.9,3.2,3.6,2.9,3.2,2.5,3.2,2.5,3.2,2.4,3.2,2.0,1.9,1.3,1.6,1.5,1.6,1.2,1.0,1.0,1.0,1.0,1.1,1.1,1.6],
    }

    conso_data = {
        "journaux télévisés": [14.4,14.0,14.2,15.3,14.7,15.6,15.3,14.9,14.3,14.0,14.1,13.7,13.4,11.1,10.9,11.1,10.5,10.6,9.8,9.5,11.0,11.0,14.0,13.0,13.0,12.0,11.6],
        "magazines et documentaires": [14.4,16.7,18.2,20.4,19.7,19.8,19.1,19.6,18.6,19.8,20.2,20.9,21.6,22.2,23.7,24.6,24.8,25.5,26.4,27.3,27.0,27.0,27.0,27.0,29.0,30.0,28.9],
        "fictions TV": [25.9,26.5,25.2,24.8,23.6,23.2,22.1,24.6,25.3,25.2,25.1,25.4,22.7,26.8,25.7,25.0,24.6,24.9,24.4,24.4,23.0,23.0,22.0,22.0,21.0,21.0,19.8],
        "films": [8.4,8.0,7.3,7.0,6.8,6.3,6.4,6.5,5.6,5.4,5.1,5.2,4.7,5.5,5.3,5.5,5.6,5.5,5.4,5.5,5.0,5.0,7.0,6.0,5.0,6.0,5.5],
        "jeux": [8.2,7.5,7.1,8.5,9.6,10.5,10.6,9.7,9.1,9.9,10.8,11.9,12.6,9.8,9.8,10.1,9.6,9.9,9.6,10.0,9.0,9.0,10.0,9.0,9.2,10.0,10.2],
        "sport": [6.8,5.4,6.5,4.8,5.6,4.6,5.2,4.1,6.2,4.5,5.3,4.1,6.0,3.8,4.8,2.9,4.3,3.1,4.3,2.9,4.0,4.0,2.0,4.0,5.0,4.0,6.8],
    }

    df_offre = pd.DataFrame(offre_data, index=YEARS_OC)
    df_offre.index.name = "annee"
    df_conso = pd.DataFrame(conso_data, index=YEARS_OC)
    df_conso.index.name = "annee"

    # INA — données agrégées annuelles (thème × année)
    ina_themes_data = {
        "International": [18.2,23.0,17.3,25.2,22.9,19.1,17.0,16.9,18.3,16.5,13.3,21.6,14.1,16.1,17.3,16.6,19.4,17.5,14.4,15.8,8.4],
        "Société": [20.7,19.3,18.2,17.5,17.1,23.1,20.2,20.0,13.3,14.6,20.2,14.1,18.3,13.2,14.8,14.5,15.1,14.2,17.4,20.1,10.8],
        "Politique France": [6.8,7.6,11.9,5.7,6.5,4.3,5.9,10.7,6.2,4.9,6.5,7.5,13.4,7.1,7.9,15.1,14.5,19.5,9.3,8.5,6.6],
        "Economie": [7.5,5.6,6.5,5.5,6.1,6.4,6.5,6.7,11.6,9.9,7.0,9.0,10.9,10.8,9.2,10.6,8.5,9.3,10.7,10.9,12.2],
        "Santé": [3.3,2.9,3.0,4.2,4.0,4.8,5.5,3.2,3.4,6.3,3.2,3.6,3.2,3.3,3.6,2.7,2.4,2.9,3.0,3.3,36.5],
        "Culture-loisirs": [8.1,7.1,7.3,6.9,6.3,6.7,7.1,7.2,8.0,7.8,10.3,9.3,7.9,8.4,7.8,7.9,7.6,7.1,6.8,7.0,4.8],
        "Sport": [9.6,5.3,8.9,4.2,5.3,7.0,9.1,6.4,6.9,6.2,8.9,5.3,7.6,5.6,4.2,5.3,5.2,2.7,5.2,3.5,2.0],
        "Catastrophes": [5.3,5.6,4.8,5.0,5.4,8.6,3.5,4.4,4.5,6.6,10.5,5.2,5.9,7.4,8.3,8.0,6.4,7.0,8.5,8.0,4.6],
        "Environnement": [5.8,3.5,4.4,5.7,3.0,4.5,4.7,5.4,3.6,3.8,4.9,4.8,3.8,4.1,4.7,5.7,3.4,3.8,5.0,6.3,3.3],
        "Faits divers": [2.5,2.8,3.8,3.8,4.2,2.9,3.6,4.0,5.0,5.4,4.7,6.2,6.3,6.3,4.6,4.3,3.5,3.6,4.7,5.9,2.7],
        "Justice": [6.8,7.3,6.6,5.1,7.1,5.3,7.2,6.4,5.7,6.5,5.3,7.2,4.9,5.2,5.6,3.5,3.5,3.7,4.9,4.3,2.4],
        "Education": [2.0,1.5,2.0,2.6,1.9,2.3,2.7,2.3,2.3,2.2,2.0,1.9,2.0,2.1,1.8,1.8,1.6,1.8,2.1,1.6,2.1],
        "Sciences et techniques": [2.2,2.4,2.3,2.5,2.7,2.6,3.0,2.2,2.1,1.9,1.4,1.5,1.7,2.1,2.1,1.9,2.3,1.8,1.7,1.5,1.5],
        "Histoire-hommages": [1.2,1.6,1.2,0.9,3.1,2.4,1.4,1.8,2.0,3.0,1.9,1.7,2.0,2.5,2.9,2.1,2.8,2.7,2.6,2.9,2.1],
    }
    INA_YEARS = list(range(2000, 2021))
    df_ina_themes = pd.DataFrame(ina_themes_data, index=INA_YEARS)
    df_ina_themes.index.name = "annee"

    # Durée moyenne par sujet (secondes)
    duree_moy = pd.Series({
        2000:89,2001:89,2002:84,2003:85,2004:83,2005:84,2006:85,2007:80,
        2008:81,2009:80,2010:83,2011:83,2012:85,2013:90,2014:91,2015:96,
        2016:96,2017:99,2018:99,2019:102,2020:105,
    }, name="duree_moy_sec")

    # Parts d'audience chaînes info
    df_pa = pd.DataFrame({
        "BFMTV": {2007:0.2,2008:0.4,2009:0.7,2010:0.9,2011:1.4,2012:1.8,2013:1.9,2014:2.0,2015:2.2,2016:2.3,2017:2.7,2018:2.6,2019:2.3,2020:2.9,2021:2.9,2022:3.3,2023:3.0},
        "CNews": {2007:0.3,2008:0.3,2009:0.5,2010:0.7,2011:0.8,2012:0.8,2013:0.8,2014:0.9,2015:1.0,2016:0.9,2017:0.6,2018:0.7,2019:0.8,2020:1.4,2021:2.0,2022:2.1,2023:2.3},
        "LCI": {2016:0.3,2017:0.6,2018:0.7,2019:1.0,2020:1.2,2021:1.1,2022:1.7,2023:2.0},
        "Franceinfo": {2017:0.3,2018:0.4,2019:0.5,2020:0.7,2021:0.7,2022:0.9,2023:0.8},
    })
    df_pa.index.name = "annee"

    # Financement
    pub_data = {
        2000:3046,2001:2866,2002:2921,2003:3008,2004:3267,2005:3313,
        2006:3495,2007:3617,2008:3476,2009:3094,2010:3441,2011:3496,
        2012:3337,2013:3219,2014:3222,2015:3242,2016:3254,2017:3286,
        2018:3425,2019:3403,2020:3027,
    }

    # Variable pour indiquer qu'on n'a pas le CSV INA granulaire
    df_ina = None

else:
    # ─── Chargement depuis les fichiers réels ───
    df_ina = charger_ina(FICHIER_INA)
    df_offre, df_conso = charger_offre_conso(FICHIER_AUDIENCE)
    df_pa = charger_parts_audience(FICHIER_AUDIENCE)
    pub_data = charger_financement(FICHIER_FINANCEMENT)

    # Calcul des indicateurs INA
    df_ina_themes = calculer_parts_thematiques_ina(df_ina)
    INA_YEARS = sorted(df_ina["annee"].unique())
    duree_moy = calculer_duree_moyenne_sujet(df_ina)


# ─── Indicateurs dérivés (communs aux deux modes) ───
df_ecart = calculer_ecart_offre_demande(df_offre, df_conso)
df_ratio = calculer_ratio_surperformance(df_offre, df_conso)
audience_info = calculer_audience_info_continue(df_pa)

print("\n" + "=" * 70)
print("  ✅ Données chargées — indicateurs calculés")
print("=" * 70)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 5 — CONSTRUCTION DES GRAPHIQUES PLOTLY
# ═════════════════════════════════════════════════════════════════════════════

LAYOUT_COMMON = dict(
    template="plotly_white",
    font=dict(family="Marianne, Calibri, Arial, sans-serif", size=12),
    hovermode="x unified",
    title_font=dict(size=14),
)

# Valeurs par défaut réutilisables
MARGIN_DEFAULT = dict(l=60, r=30, t=80, b=50)
LEGEND_DEFAULT = dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
LEGEND_BOTTOM  = dict(orientation="h", yanchor="top",    y=-0.15, xanchor="center",  x=0.5)


def fig_paradoxe_jt():
    """Graphique central : Offre vs Consommation des JT (1998–2024)."""
    years = df_offre.index.tolist()
    offre_jt = df_offre["journaux télévisés"].tolist()
    conso_jt = df_conso["journaux télévisés"].tolist()

    fig = go.Figure()

    # Zone de remplissage entre les deux courbes (demande non satisfaite)
    fig.add_trace(go.Scatter(
        x=years + years[::-1],
        y=conso_jt + offre_jt[::-1],
        fill="toself",
        fillcolor="rgba(198,40,40,0.08)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Écart demande/offre",
        hoverinfo="skip",
    ))

    # Consommation
    fig.add_trace(go.Scatter(
        x=years, y=conso_jt, name="Consommation (ce que les gens regardent)",
        line=dict(color=COLORS["jt"], width=3),
        mode="lines+markers", marker=dict(size=4),
    ))

    # Offre
    fig.add_trace(go.Scatter(
        x=years, y=offre_jt, name="Offre (ce que les chaînes diffusent)",
        line=dict(color=COLORS["jt"], width=2, dash="dash"),
        mode="lines+markers", marker=dict(size=4),
    ))

    # Annotation rupture 2011
    fig.add_vline(x=2011, line=dict(color="#999", width=1, dash="dot"))
    fig.add_annotation(x=2011, y=max(conso_jt) * 0.95,
                       text="Rupture 2011<br>intégration TNT",
                       showarrow=False, font=dict(size=10, color="#999"))

    # Annotation COVID
    fig.add_annotation(x=2020, y=14, text="COVID<br>+4.5 pts",
                       showarrow=True, arrowhead=2, arrowcolor=COLORS["jt"],
                       font=dict(size=10, color=COLORS["jt"]))

    fig.update_layout(
        **LAYOUT_COMMON,
        title="Journaux télévisés : la part dans l'offre a été divisée par deux,<br>mais la demande reste disproportionnellement élevée",
        yaxis=dict(title="% de la grille (offre) / du temps d'écoute (conso)", range=[0, 18]),
        xaxis=dict(title=""),
        margin=MARGIN_DEFAULT,
        legend=dict(orientation="h", yanchor="top", y=-0.15, xanchor="center", x=0.5),
    )
    return fig


def fig_ecart_barres(annee=2020):
    """Barres horizontales : EOD par genre pour une année donnée."""
    if annee not in df_ecart.index:
        annee = df_ecart.index[-1]

    row = df_ecart.loc[annee].sort_values()
    colors = [COLORS["jt"] if v > 0 else COLORS["magazines"] for v in row.values]

    fig = go.Figure(go.Bar(
        x=row.values, y=row.index,
        orientation="h",
        marker_color=colors,
        text=[f"{v:+.1f}" for v in row.values],
        textposition="outside",
    ))

    fig.update_layout(
        **LAYOUT_COMMON,
        title=f"Écart Consommation − Offre par genre ({annee})",
        xaxis=dict(title="Points de pourcentage", zeroline=True, zerolinewidth=2, zerolinecolor="#333"),
        yaxis=dict(title=""),
        showlegend=False,
        height=350,
        margin=MARGIN_DEFAULT,
    )
    return fig


def fig_heatmap_ecart():
    """Heatmap : EOD par genre × année — valeurs affichées uniquement sur années clés."""
    # On filtre les années clés pour éviter le chevauchement de texte
    annees_cles = [y for y in df_ecart.index if y % 5 == 0]
    df_affiche = df_ecart.loc[annees_cles]

    fig = go.Figure(go.Heatmap(
        z=df_ecart.T.values,
        x=df_ecart.index,
        y=df_ecart.columns,
        colorscale=[[0, "#1565C0"], [0.5, "#FFFFFF"], [1, "#C62828"]],
        zmid=0,
        colorbar=dict(title="pts", thickness=14, len=0.9,
                      tickfont=dict(size=11)),
        hovertemplate="<b>%{y}</b><br>%{x} : %{z:.1f} pts<extra></extra>",
    ))

    layout = {**LAYOUT_COMMON}
    layout.update(
        title="Écart offre/demande : heatmap temporelle par genre",
        height=450,
        yaxis=dict(title="", tickfont=dict(size=11)),
        xaxis=dict(title="", tickangle=0, dtick=5),
        margin=dict(l=160, r=60, t=80, b=40),
    )
    fig.update_layout(**layout)
    return fig


def fig_themes_ina(themes_selection=None):
    """Area chart : évolution thématique des JT (INA 2000–2020)."""
    if themes_selection is None:
        themes_selection = ["International", "Société", "Politique France", "Economie", "Santé"]

    fig = go.Figure()
    for theme in themes_selection:
        if theme in df_ina_themes.columns:
            fig.add_trace(go.Scatter(
                x=df_ina_themes.index, y=df_ina_themes[theme],
                name=theme,
                mode="lines",
                line=dict(color=COLORS.get(theme, "#999"), width=2.5),
                stackgroup=None,  # pas empilé par défaut
            ))

    fig.update_layout(
        **LAYOUT_COMMON,
        title="Évolution thématique des JT (% des sujets traités)",
        yaxis=dict(title="% des sujets", range=[0, 40]),
        xaxis=dict(title=""),
        margin=MARGIN_DEFAULT,
        legend=LEGEND_DEFAULT,
    )
    return fig


def fig_barbell_themes():
    """Barbell chart : comparaison 2000 vs 2019 (hors COVID).
    Rouge = recul, vert = progression, gris = stable.
    Carré bleu = 2000, rond rouge = 2019 (aligné HTML de référence).
    """
    val_2000 = df_ina_themes.loc[2000]
    val_2019 = df_ina_themes.loc[2019]
    delta = (val_2019 - val_2000).sort_values()

    fig = go.Figure()

    for theme in delta.index:
        d = delta[theme]
        if d < -2:
            line_color = "#C62828"   # rouge = recul
        elif d > 2:
            line_color = "#2E7D32"   # vert = progression
        else:
            line_color = "#929292"   # gris = stable

        x0, x9 = val_2000[theme], val_2019[theme]
        fig.add_trace(go.Scatter(
            x=[x0, x9],
            y=[theme, theme],
            mode="lines",
            line=dict(color="#E5E5E5", width=2),
            showlegend=False,
            hoverinfo="skip",
        ))
        # Carré bleu = 2000
        fig.add_trace(go.Scatter(
            x=[x0], y=[theme],
            mode="markers",
            marker=dict(size=10, color="#000091", symbol="square"),
            showlegend=False,
            hovertemplate=f"<b>{theme}</b><br>2000 : {x0:.1f}%<extra></extra>",
        ))
        # Rond rouge = 2019
        fig.add_trace(go.Scatter(
            x=[x9], y=[theme],
            mode="markers",
            marker=dict(size=10, color=line_color, symbol="circle"),
            showlegend=False,
            hovertemplate=f"<b>{theme}</b><br>2019 : {x9:.1f}% (Δ {d:+.1f} pt)<extra></extra>",
        ))

    # Légende manuelle (alignée HTML de référence)
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers",
                             marker=dict(size=10, color="#000091", symbol="square"),
                             name="2000 (départ)"))
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers",
                             marker=dict(size=10, color="#E1000F", symbol="circle"),
                             name="2019 (arrivée)"))

    fig.update_layout(
        **LAYOUT_COMMON,
        title="Chaque thème en 2000 vs 2019 (hors effet COVID 2020)",
        xaxis=dict(title="% des sujets de JT", zeroline=True,
                   zerolinewidth=1, zerolinecolor="#E5E5E5"),
        yaxis=dict(title="", tickfont=dict(size=11)),
        height=520,
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="left", x=0, font=dict(size=11)),
        margin=MARGIN_DEFAULT,
    )
    return fig


def fig_duree_moyenne():
    """Line chart : durée moyenne par sujet (secondes)."""
    fig = go.Figure(go.Scatter(
        x=duree_moy.index, y=duree_moy.values,
        mode="lines+markers",
        line=dict(color=COLORS["jt"], width=2.5),
        marker=dict(size=5),
    ))

    fig.update_layout(
        **LAYOUT_COMMON,
        title="Durée moyenne par sujet de JT (secondes)",
        yaxis=dict(title="Secondes par sujet", range=[70, 115]),
        xaxis=dict(title=""),
        margin=MARGIN_DEFAULT,
        legend=LEGEND_DEFAULT,
    )

    fig.add_annotation(x=2010, y=83, text="89→105 sec (+18%)<br>Moins de sujets, plus longs",
                       showarrow=False, font=dict(size=11, color="#666"))
    return fig


def fig_info_continue():
    """Multi-line : parts d'audience des chaînes info continue."""
    fig = go.Figure()
    for chaine in ["BFMTV", "CNews", "LCI", "Franceinfo"]:
        if chaine in df_pa.columns:
            data = df_pa[chaine].dropna()
            fig.add_trace(go.Scatter(
                x=data.index, y=data.values,
                name=chaine,
                line=dict(color=COLORS.get(chaine, "#999"), width=2.5),
                mode="lines+markers", marker=dict(size=4),
            ))

    # Total
    fig.add_trace(go.Scatter(
        x=audience_info.index, y=audience_info.values,
        name="Total info continue",
        line=dict(color="#333", width=3, dash="dot"),
        mode="lines",
    ))

    fig.update_layout(
        **LAYOUT_COMMON,
        title="L'essor des chaînes d'info en continu (parts d'audience %)",
        yaxis=dict(title="% d'audience", range=[0, 10]),
        xaxis=dict(title=""),
        margin=MARGIN_DEFAULT,
        legend=LEGEND_DEFAULT,
    )
    return fig


def fig_financement():
    """Line chart : recettes publicitaires TV."""
    years = sorted(pub_data.keys())
    vals = [pub_data[y] for y in years]

    fig = go.Figure(go.Scatter(
        x=years, y=vals,
        mode="lines+markers",
        line=dict(color=COLORS["films"], width=2.5),
        marker=dict(size=5),
        fill="tozeroy",
        fillcolor="rgba(230,81,0,0.06)",
    ))

    fig.update_layout(
        **LAYOUT_COMMON,
        title="Recettes publicitaires nettes de la TV (M€ courants)",
        yaxis=dict(title="Millions d'euros", range=[2500, 4000]),
        xaxis=dict(title=""),
        margin=MARGIN_DEFAULT,
        legend=LEGEND_DEFAULT,
    )

    fig.add_annotation(x=2007, y=3617, text="Pic 2007<br>3 617 M€",
                       showarrow=True, arrowhead=2)
    fig.add_annotation(x=2020, y=3027, text="2020<br>3 027 M€<br>(−16% vs pic)",
                       showarrow=True, arrowhead=2)
    return fig




# ═════════════════════════════════════════════════════════════════════════════
# SECTION 6 — APPLICATION DASH  (design DSFR-v3, aligné sur index.html)
# ═════════════════════════════════════════════════════════════════════════════

app = Dash(
    __name__,
    title="La Grande Inversion — ODU S4",
    suppress_callback_exceptions=True,
)

# ─── Tokens DSFR (miroir exact du HTML de référence) ───
DS = {
    "blue":        "#000091",
    "blueLight":   "#E3E3FD",
    "blueSurf":    "#F5F5FE",
    "red":         "#E1000F",
    "green":       "#00A95F",
    "greenSurf":   "#B8FEC9",
    "orange":      "#E4794A",
    "orangeSurf":  "#FFE9E6",
    "grey950":     "#161616",
    "grey800":     "#3A3A3A",
    "grey625":     "#666666",
    "grey425":     "#929292",
    "grey200":     "#E5E5E5",
    "grey100":     "#F0F0F0",
    "grey50":      "#F6F6F6",
    "white":       "#FFFFFF",
    "info":        "#0063CB",
    "infoSurf":    "#E8EDFF",
    "warn":        "#B34000",
    "warnSurf":    "#FFE9E6",
    "success":     "#18753C",
    "successSurf": "#B8FEC9",
}

# ─── Composants partagés (fidèles au HTML de référence) ───

def card(children, accent=None, style=None):
    """Card DSFR : fond blanc, bordure grise, accent gauche optionnel."""
    base = {
        "background":    DS["white"],
        "border":        f"1px solid {DS['grey200']}",
        "borderLeft":    f"3px solid {accent}" if accent else f"1px solid {DS['grey200']}",
        "padding":       "16px 20px",
        "marginBottom":  "12px",
    }
    if style:
        base.update(style)
    return html.Div(children, style=base)


def kpi(value, label, unit=None, color=None, bg=None):
    """KPI DSFR : valeur large + unité + label, souligné couleur."""
    color = color or DS["blue"]
    bg    = bg    or DS["blueSurf"]
    children = [
        html.Div(value, style={
            "fontSize": "clamp(22px,4vw,32px)", "fontWeight": 800, "color": color,
        }),
    ]
    if unit:
        children.append(html.Div(unit, style={
            "fontSize": "10px", "color": color, "fontWeight": 600,
        }))
    children.append(html.Div(label, style={
        "fontSize": "11px", "color": DS["grey625"], "marginTop": "4px",
    }))
    return html.Div(children, style={
        "background":    bg,
        "padding":       "14px 12px",
        "textAlign":     "center",
        "flex":          "1 1 140px",
        "minWidth":      "110px",
        "borderBottom":  f"3px solid {color}",
    })


def alert(children, title=None, type_="info"):
    """Alert DSFR : info (bleu) ou warning (orange)."""
    cfg = {
        "info":    {"bg": DS["infoSurf"],    "b": DS["info"],    "i": "ℹ️"},
        "warning": {"bg": DS["warnSurf"], "b": DS["warn"], "i": "⚠️"},
        "success": {"bg": DS["successSurf"], "b": DS["success"], "i": "✓"},
    }
    s = cfg.get(type_, cfg["info"])
    inner = []
    if title:
        inner.append(html.Div(
            f"{s['i']} {title}",
            style={"fontWeight": 700, "fontSize": "12px", "color": s["b"], "marginBottom": "2px"},
        ))
    inner.append(html.Div(children, style={"fontSize": "12px", "color": DS["grey800"], "lineHeight": "1.6"}))
    return html.Div(inner, style={
        "background":   s["bg"],
        "borderLeft":   f"3px solid {s['b']}",
        "padding":      "10px 14px",
        "marginBottom": "10px",
    })


def badge(text, color=None, bg=None):
    color = color or DS["blue"]
    bg    = bg    or DS["blueLight"]
    return html.Span(text, style={
        "display":       "inline-block",
        "padding":       "2px 8px",
        "borderRadius":  "4px",
        "fontSize":      "10px",
        "fontWeight":    700,
        "color":         color,
        "background":    bg,
        "marginRight":   "6px",
        "marginBottom":  "4px",
    })


def reading_guide(children):
    """Encadré 💡 Comment lire — identique au HTML de référence."""
    return html.Div([
        html.Span("💡 "),
        html.Strong("Comment lire : "),
        children,
    ], style={
        "background":   DS["blueSurf"],
        "borderLeft":   f"3px solid {DS['blue']}",
        "padding":      "8px 12px",
        "marginTop":    "8px",
        "marginBottom": "4px",
        "fontSize":     "11px",
        "color":        DS["grey800"],
        "lineHeight":   "1.6",
    })


# ─── Lexique (miroir du HTML de référence) ───
LEXIQUE = [
    {"terme": "EOD",              "cat": "Indicateur",   "def": "Écart Offre/Demande = Consommation(%) − Offre(%). Mesure le déséquilibre entre ce que les chaînes proposent et ce que les Français regardent."},
    {"terme": "RS",               "cat": "Indicateur",   "def": "Ratio de Surperformance = Consommation / Offre. Un RS de 5,3 signifie que les JT sont regardés 5,3× plus que leur poids dans les grilles."},
    {"terme": "JT",               "cat": "Média",        "def": "Journal Télévisé. Émission d'information structurée, diffusée à heure fixe (midi, 20h…), distincte des chaînes d'info en continu."},
    {"terme": "Offre TV",         "cat": "Média",        "def": "Part des journaux télévisés dans le volume total des programmes diffusés, exprimée en %."},
    {"terme": "Consommation TV",  "cat": "Médiamétrie",  "def": "Part d'audience des JT dans le total des minutes regardées, mesurée par Médiamétrie (panel audimétrique)."},
    {"terme": "Part d'audience",  "cat": "Médiamétrie",  "def": "Pourcentage de téléspectateurs regardant un programme parmi l'ensemble des personnes regardant la TV à cet instant."},
    {"terme": "Info continue",    "cat": "Média",        "def": "Chaînes diffusant de l'information 24h/24 (BFM TV, CNews, LCI). À distinguer des JT classiques dans l'analyse de l'offre."},
    {"terme": "TNT",              "cat": "Média",        "def": "Télévision Numérique Terrestre. Lancée en 2005, elle a multiplié les chaînes gratuites, modifiant structurellement l'offre."},
    {"terme": "Rupture 2011",     "cat": "Méthodologie", "def": "En 2011, Médiamétrie a élargi son panel de 6 à 27 chaînes. Les séries avant/après ne sont pas directement comparables."},
    {"terme": "INA",              "cat": "Institution",  "def": "Institut National de l'Audiovisuel. Archive ~268 000 émissions indexées, source principale pour l'analyse de l'offre."},
    {"terme": "Médiamétrie",      "cat": "Institution",  "def": "Organisme de mesure d'audience français. Fournit les données Médiamat (audience TV)."},
    {"terme": "Arcom",            "cat": "Institution",  "def": "Autorité de Régulation de la Communication Audiovisuelle et Numérique. Issu de la fusion CSA + Hadopi (2022)."},
    {"terme": "Frictionless Data","cat": "Technique",    "def": "Standard de documentation des données (datapackage.json). Utilisé pour décrire chaque dataset de façon interopérable."},
    {"terme": "DCAT",             "cat": "Technique",    "def": "Data Catalog Vocabulary. Standard W3C pour les métadonnées, requis par data.gouv.fr."},
    {"terme": "SVOD",             "cat": "Média",        "def": "Subscription Video On Demand (Netflix, Disney+…). Concurrence structurelle aux JT pour le temps d'écran."},
    {"terme": "Magazines TV",     "cat": "Média",        "def": "Émissions de flux (reportages, débats) distinctes des JT. Inclus ou exclus selon la définition retenue de l'information télévisée."},
]

CAT_COLORS = {
    "Indicateur":   (DS["red"],       DS["orangeSurf"]),
    "Média":        (DS["blue"],        DS["blueLight"]),
    "Médiamétrie":  (DS["green"],     DS["greenSurf"]),
    "Institution":  (DS["orange"], "#FFF3EE"),
    "Technique":    (DS["grey625"],           DS["grey100"]),
    "Méthodologie": ("#6A1A9A",               "#F3E5FF"),
}

LEXIQUE_CATS = ["Tous", "Indicateur", "Média", "Médiamétrie", "Institution", "Technique", "Méthodologie"]


def lexique_card(item):
    color, bg = CAT_COLORS.get(item["cat"], (DS["grey625"], DS["grey100"]))
    return card([
        html.Div([
            html.Span(item["terme"], style={
                "fontSize": "13px", "fontWeight": 800, "color": DS["grey950"],
            }),
            badge(item["cat"], color=color, bg=bg),
        ], style={"display": "flex", "alignItems": "flex-start",
                  "justifyContent": "space-between", "marginBottom": "6px"}),
        html.Div(item["def"], style={
            "fontSize": "12px", "color": DS["grey800"], "lineHeight": "1.6",
        }),
    ], accent=color)


# ─── Layout DSFR ───
TABS_DEF = [
    ("paradox",   "Le Paradoxe"),
    ("themes",    "Thèmes des JT"),
    ("ecosystem", "Écosystème"),
    ("opendata",  "Données ouvertes"),
    ("lexique",   "📖 Lexique"),
]

app.layout = html.Div([

    # HEADER — fond bleu France
    html.Header([
        html.Div("data.gouv.fr · ODU Saison 4",
                 style={"fontSize": "10px", "opacity": ".7", "marginBottom": "2px"}),
        html.Div("La Grande Inversion — Les Françaises et Français face à l'information",
                 style={"fontSize": "clamp(14px,3vw,20px)", "fontWeight": 800,
                        "letterSpacing": "-0.02em"}),
        html.Div("Paradoxe offre/demande des journaux télévisés · 1998–2024",
                 style={"fontSize": "11px", "opacity": ".8", "marginTop": "2px"}),
    ], style={
        "background": DS["blue"], "color": DS["white"],
        "padding": "12px clamp(12px,4vw,40px)",
    }),

    # NAV — onglets DSFR (boutons natifs, pas dcc.Tabs)
    html.Nav([
        html.Button(
            label,
            id=f"tab-btn-{val}",
            n_clicks=0,
            style={
                "padding": "10px 16px", "fontSize": "12px", "fontWeight": 600,
                "cursor": "pointer", "border": "none", "background": "transparent",
                "color": DS["blue"] if val == "paradox" else DS["grey625"],
                "borderBottom": f"2px solid {DS['blue']}" if val == "paradox"
                                else "2px solid transparent",
                "whiteSpace": "nowrap",
            },
        )
        for val, label in TABS_DEF
    ], style={
        "background": DS["white"],
        "borderBottom": f"1px solid {DS['grey200']}",
        "padding": "0 clamp(12px,4vw,40px)",
        "display": "flex", "gap": "0", "overflowX": "auto",
    }),

    # CONTENU dynamique
    html.Main(
        html.Div(id="tab-content"),
        style={
            "maxWidth": "900px", "margin": "0 auto",
            "padding": "20px clamp(12px,4vw,40px)",
        },
    ),

    # Store onglet actif
    dcc.Store(id="active-tab", data="paradox"),

    # FOOTER
    html.Footer([
        html.Div("Sources : INA (Licence Ouverte Etalab 2.0) · Médiamétrie (Médiamat) · IREP · CNC",
                 style={"fontSize": "10px", "color": DS["grey425"]}),
        html.Div("Projet ODU Saison 4 · data.gouv.fr · Licence Ouverte Etalab 2.0",
                 style={"fontSize": "10px", "color": DS["grey425"], "marginTop": "2px"}),
    ], style={
        "background": DS["white"],
        "borderTop": f"3px solid {DS['blue']}",
        "padding": "16px clamp(12px,4vw,40px)",
        "textAlign": "center", "marginTop": "20px",
    }),

], style={
    "fontFamily": "Marianne, Calibri, Arial, sans-serif",
    "background": DS["grey50"], "minHeight": "100vh",
})


# ─── Callback : switch onglet ───
@callback(
    Output("active-tab", "data"),
    [Input(f"tab-btn-{val}", "n_clicks") for val, _ in TABS_DEF],
    prevent_initial_call=True,
)
def switch_tab(*args):
    from dash import ctx
    if not ctx.triggered_id:
        return "paradox"
    return ctx.triggered_id.replace("tab-btn-", "")


# ─── Callback : style des boutons nav ───
@callback(
    [Output(f"tab-btn-{val}", "style") for val, _ in TABS_DEF],
    Input("active-tab", "data"),
)
def update_nav_styles(active):
    active = active or "paradox"
    return [
        {
            "padding": "10px 16px", "fontSize": "12px", "fontWeight": 600,
            "cursor": "pointer", "border": "none", "background": "transparent",
            "color": DS["blue"] if val == active else DS["grey625"],
            "borderBottom": f"2px solid {DS['blue']}" if val == active
                            else "2px solid transparent",
            "whiteSpace": "nowrap",
        }
        for val, _ in TABS_DEF
    ]


# ─── Callback : rendu du contenu ───
@callback(Output("tab-content", "children"), Input("active-tab", "data"))
def render_tab(tab):
    tab = tab or "paradox"

    # ══════════════════════════════════════════════════════
    # VUE 1 : LE PARADOXE
    # ══════════════════════════════════════════════════════
    if tab == "paradox":
        derniere_annee = df_ecart.index[-1]
        eod_jt  = df_ecart.loc[derniere_annee, "journaux télévisés"]
        rs_jt   = df_ratio.loc[derniere_annee, "journaux télévisés"]
        offre_first = df_offre["journaux télévisés"].iloc[0]
        offre_last  = df_offre["journaux télévisés"].iloc[-1]
        conso_first = df_conso["journaux télévisés"].iloc[0]
        conso_last  = df_conso["journaux télévisés"].iloc[-1]
        pct_offre = round((offre_last - offre_first) / offre_first * 100)
        pct_conso = round((conso_last - conso_first) / conso_first * 100)

        return html.Div([
            # KPIs — 4 tuiles comme dans le HTML de référence
            html.Div([
                kpi(f"×{rs_jt:.1f}", "Ratio de surperformance (RS)",
                    unit=f"en {derniere_annee}",
                    color=DS["red"], bg=DS["orangeSurf"]),
                kpi(f"+{eod_jt:.1f} pt", "Écart Offre/Demande (EOD)",
                    unit=f"en {derniere_annee}",
                    color=DS["red"], bg=DS["orangeSurf"]),
                kpi(f"{pct_offre:+d}%", "Offre JT depuis 1998",
                    color=DS["blue"]),
                kpi(f"{pct_conso:+d}%", "Conso JT depuis 1998",
                    color=DS["green"], bg=DS["greenSurf"]),
            ], style={"display": "flex", "flexWrap": "wrap",
                      "gap": "8px", "marginBottom": "16px"}),

            # Graphique principal
            card([
                dcc.Graph(figure=fig_paradoxe_jt(), config={"displayModeBar": False}),
                reading_guide(
                    "La courbe pleine = consommation (ce que les Français regardent). "
                    "La courbe pointillée = offre (ce que les chaînes diffusent). "
                    "La zone rose = écart structurel persistant."
                ),
            ], accent=DS["blue"]),

            # EOD barres — pleine largeur
            card([
                dcc.Graph(figure=fig_ecart_barres(derniere_annee),
                          config={"displayModeBar": False}),
                reading_guide(
                    "Rouge = demande excédentaire (les Français en veulent plus que l'offre). "
                    "Bleu = suroffre. Zéro = équilibre parfait."
                ),
            ], accent=DS["red"]),

            # Heatmap — pleine largeur
            card([
                dcc.Graph(figure=fig_heatmap_ecart(),
                          config={"displayModeBar": False}),
                reading_guide(
                    "Rouge intense = forte demande excédentaire. "
                    "Bleu = suroffre. Chaque cellule = EOD pour un genre et une année."
                ),
            ], accent=DS["orange"]),

            # Alertes méthodologiques — identiques au HTML de référence
            alert("Extension du panel Médiamétrie de 6 à 27 chaînes. "
                  "Les séries avant/après ne sont pas directement comparables.",
                  title="Rupture méthodologique 2011", type_="warning"),
            alert("Pic de consommation d'information exceptionnel. "
                  "Valeur à isoler dans les analyses tendancielles.",
                  title="COVID 2020", type_="warning"),
        ])

    # ══════════════════════════════════════════════════════
    # VUE 2 : THÈMES DES JT
    # ══════════════════════════════════════════════════════
    elif tab == "themes":
        return html.Div([
            alert("~268 424 émissions indexées. La part thématique = nb sujets(thème) / total × 100. "
                  "Données 2000–2020 (COVID 2020 visible mais à interpréter avec précaution).",
                  title="Source INA", type_="info"),

            # Sélecteur de thèmes
            card([
                html.Div("Sélectionner les thèmes à afficher :", style={
                    "fontWeight": 700, "fontSize": "13px",
                    "color": DS["grey950"], "marginBottom": "8px",
                }),
                dcc.Checklist(
                    id="theme-checklist",
                    options=[{"label": f" {t}", "value": t} for t in df_ina_themes.columns],
                    value=["International", "Société", "Politique France", "Economie", "Santé"],
                    inline=True,
                    style={"fontSize": "12px"},
                    inputStyle={"marginRight": "4px"},
                    labelStyle={"marginRight": "12px", "color": DS["grey800"]},
                ),
            ], accent=DS["blue"]),

            # Évolution thématique
            card([
                dcc.Graph(id="graph-themes", config={"displayModeBar": False}),
                reading_guide(
                    "Chaque courbe = part d'un thème dans les sujets traités par les JT (%). "
                    "Le pic Santé en 2020 correspond à la couverture COVID."
                ),
            ], accent=DS["blue"]),

            # Barbell 2000 vs 2019
            card([
                dcc.Graph(figure=fig_barbell_themes(), config={"displayModeBar": False}),
                reading_guide(
                    "Chaque ligne relie la valeur 2000 à la valeur 2019. "
                    "2019 retenu (hors COVID). Rouge = recul, vert = progression."
                ),
            ], accent=DS["red"]),

            # Durée moyenne
            card([
                dcc.Graph(figure=fig_duree_moyenne(), config={"displayModeBar": False}),
                reading_guide(
                    "La durée moyenne par sujet augmente de 89 à 105 secondes (+18%). "
                    "Moins de sujets, traités plus longuement."
                ),
            ], accent=DS["orange"]),
        ])

    # ══════════════════════════════════════════════════════
    # VUE 3 : ÉCOSYSTÈME
    # ══════════════════════════════════════════════════════
    elif tab == "ecosystem":
        # KPIs financement
        pub_last   = list(pub_data.values())[-1]
        pub_years  = sorted(pub_data.keys())
        return html.Div([
            # KPIs — 3 tuiles comme dans le HTML de référence
            html.Div([
                kpi(f"{pub_last:,}".replace(",", " "),
                    "Recettes pub TV", unit=f"M€ ({pub_years[-1]})",
                    color=DS["red"], bg="#FFF0F0"),
                kpi("8,1%", "Audience cumulée info continue",
                    unit="en 2023",
                    color=DS["blue"], bg=DS["blueSurf"]),
                kpi("×2,5", "Audience info continue vs 2010",
                    color=DS["green"], bg=DS["greenSurf"]),
            ], style={"display": "flex", "flexWrap": "wrap",
                      "gap": "8px", "marginBottom": "16px"}),

            # Info continue
            card([
                dcc.Graph(figure=fig_info_continue(), config={"displayModeBar": False}),
                reading_guide(
                    "Parts d'audience individuelles et total cumulé (pointillé). "
                    "L'essor post-2017 coïncide avec la gratuité de LCI et le repositionnement de CNews."
                ),
            ], accent=DS["blue"]),

            # Financement
            card([
                dcc.Graph(figure=fig_financement(), config={"displayModeBar": False}),
                reading_guide(
                    "Recettes pub en euros courants. La stagnation masque une baisse réelle "
                    "d'environ −30% en euros constants depuis le pic de 2007."
                ),
            ], accent=DS["red"]),

            # Encadré interprétatif
            card([
                html.Div("🔗 Comment tout se connecte", style={
                    "fontSize": "13px", "fontWeight": 700,
                    "color": DS["green"], "marginBottom": "8px",
                }),
                html.P([
                    "Les recettes publicitaires stagnent en euros courants (−30% réels depuis 2000). "
                    "Sous cette pression, les chaînes réduisent les formats coûteux au profit de "
                    "magazines en plateau. Parallèlement, la demande d'information est captée par "
                    "les chaînes d'info en continu, dont l'audience cumulée atteint ",
                    html.Strong("8,1% en 2023"),
                    " — davantage que Canal+, Arte ou France 5 individuellement.",
                ], style={"fontSize": "12px", "color": DS["grey800"],
                          "lineHeight": "1.7", "margin": 0}),
            ], accent=DS["green"]),

            alert("IREP (recettes pub) · CNC (rapport annuel) · Médiamétrie (parts d'audience). "
                  "Données en euros courants non déflatés.",
                  title="Sources", type_="info"),
        ])

    # ══════════════════════════════════════════════════════
    # VUE 4 : DONNÉES OUVERTES
    # ══════════════════════════════════════════════════════
    elif tab == "opendata":
        HEADERS = ["Dataset", "Source", "Format", "Licence", "Couverture"]
        ROWS = [
            ["Grilles INA",        "INA",          "CSV (Latin-1, ;)", "Etalab 2.0",   "268 424 émissions"],
            ["Audience Médiamat",  "Médiamétrie",  "Excel O&C",        "Propriétaire", "~30 ans"],
            ["Recettes pub",       "IREP",         "PDF/XLS",          "Libre",         "2000–2024"],
            ["Financement CNC",    "CNC",          "PDF",              "Libre",         "2000–2024"],
        ]

        def td(content, j):
            return html.Td(content, style={
                "padding": "6px 8px",
                "borderBottom": f"1px solid {DS['grey200']}",
                "color": DS["blue"] if j == 0 else DS["grey800"],
                "fontSize": "11px" if j == 0 else "12px",
            })

        return html.Div([
            # Tableau sources
            card([
                html.Div("Sources de données", style={
                    "fontSize": "13px", "fontWeight": 700, "marginBottom": "8px",
                }),
                html.Div(style={"overflowX": "auto"}, children=[
                    html.Table([
                        html.Thead(html.Tr([
                            html.Th(h, style={
                                "textAlign": "left", "padding": "6px 8px",
                                "borderBottom": f"2px solid {DS['blue']}",
                                "color": DS["blue"], "fontSize": "11px",
                            }) for h in HEADERS
                        ])),
                        html.Tbody([
                            html.Tr(
                                [td(c, j) for j, c in enumerate(row)],
                                style={"background": DS["grey50"] if i % 2 == 0 else DS["white"]},
                            )
                            for i, row in enumerate(ROWS)
                        ]),
                    ], style={"width": "100%", "borderCollapse": "collapse"}),
                ]),
            ], accent=DS["blue"]),

            # Indicateurs + stack
            html.Div([
                card([
                    html.Div("Indicateurs", style={
                        "fontSize": "13px", "fontWeight": 700, "marginBottom": "6px",
                    }),
                    html.Div([
                        html.P([html.Strong("EOD", style={"color": DS["red"]}),
                                " = Consommation(%) − Offre(%)"],
                               style={"margin": "0 0 6px", "fontSize": "12px",
                                      "color": DS["grey800"], "lineHeight": "1.8"}),
                        html.P([html.Strong("RS", style={"color": DS["red"]}),
                                " = Consommation / Offre"],
                               style={"margin": "0 0 6px", "fontSize": "12px",
                                      "color": DS["grey800"], "lineHeight": "1.8"}),
                        html.P([html.Strong("Parts INA", style={"color": DS["red"]}),
                                " = nb_sujets / total × 100"],
                               style={"margin": 0, "fontSize": "12px",
                                      "color": DS["grey800"], "lineHeight": "1.8"}),
                    ]),
                ]),
                card([
                    html.Div("Stack open source", style={
                        "fontSize": "13px", "fontWeight": 700, "marginBottom": "6px",
                    }),
                    html.Div([
                        html.Div([
                            html.Span("+ ", style={"color": DS["green"], "fontWeight": 700}),
                            t,
                        ], style={"fontSize": "12px", "color": DS["grey800"], "lineHeight": "1.8"})
                        for t in ["Python 3.10+", "pandas 2.x", "Plotly + Dash 2.x",
                                  "DuckDB", "Frictionless Data", "Git + GitHub"]
                    ]),
                ]),
            ], style={"display": "grid",
                      "gridTemplateColumns": "repeat(auto-fit,minmax(280px,1fr))",
                      "gap": "12px"}),

            alert("Tous les datasets sont documentés via datapackage.json (Frictionless Data), "
                  "compatible DCAT pour l'intégration dans data.gouv.fr.",
                  title="Métadonnées Frictionless Data", type_="info"),
        ])

    # ══════════════════════════════════════════════════════
    # VUE 5 : LEXIQUE (avec filtres par catégorie)
    # ══════════════════════════════════════════════════════
    elif tab == "lexique":
        return html.Div([
            html.Div(
                "Tous les termes et concepts utilisés dans ce projet.",
                style={"fontSize": "12px", "color": DS["grey625"], "marginBottom": "16px"},
            ),
            # Filtres par catégorie
            html.Div(id="lexique-filtre-bar", children=[
                html.Button(cat, id=f"lex-btn-{cat}", n_clicks=0, style={
                    "padding": "4px 12px", "fontSize": "11px", "fontWeight": 700,
                    "cursor": "pointer",
                    "border": f"1px solid {DS['blue'] if cat == 'Tous' else DS['grey200']}",
                    "background": DS["blue"] if cat == "Tous" else DS["white"],
                    "color": DS["white"] if cat == "Tous" else DS["grey800"],
                    "borderRadius": "2px",
                })
                for cat in LEXIQUE_CATS
            ], style={"display": "flex", "flexWrap": "wrap", "gap": "6px", "marginBottom": "16px"}),
            # Cards lexique
            html.Div(id="lexique-cards"),
            dcc.Store(id="lexique-filtre", data="Tous"),
        ])

    return html.Div("Onglet inconnu", style={"color": DS["grey625"]})


# ─── Callbacks thèmes INA ───
@callback(
    Output("graph-themes", "figure"),
    Input("theme-checklist", "value"),
    prevent_initial_call=False,
)
def update_themes_graph(selected_themes):
    if not selected_themes:
        selected_themes = ["International"]
    return fig_themes_ina(selected_themes)


# ─── Callbacks lexique : filtre ───
@callback(
    Output("lexique-filtre", "data"),
    [Input(f"lex-btn-{cat}", "n_clicks") for cat in LEXIQUE_CATS],
    prevent_initial_call=True,
)
def switch_lexique_filtre(*args):
    from dash import ctx
    if not ctx.triggered_id:
        return "Tous"
    return ctx.triggered_id.replace("lex-btn-", "")


@callback(
    Output("lexique-cards", "children"),
    Input("lexique-filtre", "data"),
)
def render_lexique(filtre):
    filtre = filtre or "Tous"
    items = LEXIQUE if filtre == "Tous" else [l for l in LEXIQUE if l["cat"] == filtre]
    return html.Div(
        [lexique_card(item) for item in items],
        style={
            "display": "grid",
            "gridTemplateColumns": "repeat(auto-fit,minmax(300px,1fr))",
            "gap": "10px",
        },
    )


@callback(
    [Output(f"lex-btn-{cat}", "style") for cat in LEXIQUE_CATS],
    Input("lexique-filtre", "data"),
)
def update_lex_btn_styles(filtre):
    filtre = filtre or "Tous"
    return [
        {
            "padding": "4px 12px", "fontSize": "11px", "fontWeight": 700,
            "cursor": "pointer",
            "border": f"1px solid {DS['blue'] if cat == filtre else DS['grey200']}",
            "background": DS["blue"] if cat == filtre else DS["white"],
            "color": DS["white"] if cat == filtre else DS["grey800"],
            "borderRadius": "2px",
        }
        for cat in LEXIQUE_CATS
    ]

# ═════════════════════════════════════════════════════════════════════════════
# SECTION 7 — EXPORT DES DONNÉES NETTOYÉES
# ═════════════════════════════════════════════════════════════════════════════

def exporter_donnees_nettoyees(output_dir="data/clean"):
    """
    Exporte tous les datasets nettoyés en CSV UTF-8.
    À appeler une fois après le chargement des données.

    Usage :
        python -c "from app import exporter_donnees_nettoyees; exporter_donnees_nettoyees()"
    """
    os.makedirs(output_dir, exist_ok=True)

    # 1. INA nettoyé
    if df_ina is not None:
        df_ina.to_csv(
            os.path.join(output_dir, "ina_jt_2000_2020.csv"),
            index=False, encoding="utf-8",
        )
        print(f"✅ ina_jt_2000_2020.csv ({len(df_ina):,} lignes)")

    # 2. Offre
    df_offre.to_csv(os.path.join(output_dir, "offre_genre_1998_2024.csv"), encoding="utf-8")
    print(f"✅ offre_genre_1998_2024.csv ({len(df_offre)} lignes)")

    # 3. Consommation
    df_conso.to_csv(os.path.join(output_dir, "conso_genre_1998_2024.csv"), encoding="utf-8")
    print(f"✅ conso_genre_1998_2024.csv ({len(df_conso)} lignes)")

    # 4. Écart offre/demande
    df_ecart.to_csv(os.path.join(output_dir, "ecart_offre_demande.csv"), encoding="utf-8")
    print(f"✅ ecart_offre_demande.csv ({len(df_ecart)} lignes)")

    # 5. Ratio surperformance
    df_ratio.to_csv(os.path.join(output_dir, "ratio_surperformance.csv"), encoding="utf-8")
    print(f"✅ ratio_surperformance.csv ({len(df_ratio)} lignes)")

    # 6. Thèmes INA
    df_ina_themes.to_csv(os.path.join(output_dir, "themes_ina_pct.csv"), encoding="utf-8")
    print(f"✅ themes_ina_pct.csv ({len(df_ina_themes)} lignes)")

    # 7. Audience info continue
    pd.DataFrame({"total_info_continue": audience_info}).to_csv(
        os.path.join(output_dir, "audience_info_continue.csv"), encoding="utf-8",
    )
    print(f"✅ audience_info_continue.csv ({len(audience_info)} lignes)")

    # 8. Financement
    pd.DataFrame(
        {"recettes_pub_M€": pub_data}.items(),
        columns=["annee", "recettes_pub_M€"],
    ).to_csv(os.path.join(output_dir, "financement_pub_tv.csv"), index=False, encoding="utf-8")
    print(f"✅ financement_pub_tv.csv ({len(pub_data)} lignes)")

    print(f"\n📂 Tous les fichiers exportés dans : {output_dir}/")


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 8 — POINT D'ENTRÉE
# ═════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("\n🚀 Lancement du dashboard...")
    print("   → Ouvrir http://localhost:8050 dans ton navigateur\n")
    app.run(debug=True, host="0.0.0.0", port=8050)
