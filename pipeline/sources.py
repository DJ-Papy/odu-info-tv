"""Chargement des sources brutes en tables « propres » (format long, une ligne = une mesure).

Aucune valeur n'est modifiée : on ne fait que lire, nommer et typer. Les contrôles de
qualité sont dans tests/test_pipeline.py.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
FICHIER_AUDIENCE = RACINE / "data" / "raw" / "cnc" / "audience_de_la_television.xlsx"
DOSSIER_INA = RACINE / "data" / "raw" / "ina"

# Régimes de périmètre de l'onglet O&C, d'après la note de bas de tableau du CNC.
# R1 : 6 chaînes historiques gratuites (France 5 en 3h-19h jusqu'en 2009, 24h/24 en 2010).
# R2 : chaînes nationales gratuites hors chaînes d'information (TNT), dont la liste change
#      encore en 2013, 2014, 2016, 2021 et 2025.
REGIMES = {"R1 historique (6 chaînes)": (1998, 2010), "R2 TNT (hors chaînes info)": (2011, 2100)}


def regime(annee: int) -> str:
    for nom, (debut, fin) in REGIMES.items():
        if debut <= annee <= fin:
            return nom
    raise ValueError(f"année hors régime : {annee}")


def _bloc(df: pd.DataFrame, titre: str) -> pd.DataFrame:
    """Repère un tableau par son titre (plutôt que par des numéros de ligne fixes)."""
    col0 = df[0].astype(str).str.strip()
    i_titre = col0[col0.str.startswith(titre)].index
    if len(i_titre) != 1:
        raise ValueError(f"titre introuvable ou ambigu : {titre!r}")
    i = i_titre[0] + 1
    while pd.isna(df.iloc[i, 1]):  # ligne d'en-tête des années
        i += 1
    annees = pd.to_numeric(df.iloc[i, 1:], errors="coerce")
    cols = annees.dropna().index
    lignes = []
    j = i + 1
    while str(df.iloc[j, 0]).strip().lower() != "total":
        genre = str(df.iloc[j, 0]).strip()
        for c in cols:
            lignes.append({"annee": int(annees[c]), "genre": genre, "part": float(df.iloc[j, c])})
        j += 1
    total = pd.to_numeric(df.iloc[j, cols]).to_numpy()
    out = pd.DataFrame(lignes)
    out.attrs["total_publie"] = dict(zip(annees[cols].astype(int), total))
    return out


def charger_offre_conso(fichier: Path = FICHIER_AUDIENCE) -> pd.DataFrame:
    """Onglet O&C du CNC → colonnes : annee, genre, mesure (offre|conso), part (%), regime, arrondi_unite."""
    brut = pd.read_excel(fichier, sheet_name="O&C", header=None)
    offre = _bloc(brut, "Structure de l'offre TV").assign(mesure="offre")
    conso = _bloc(brut, "Structure de la consommation TV").assign(mesure="conso")
    oc = pd.concat([offre, conso], ignore_index=True)
    oc["regime"] = oc["annee"].map(regime)
    # Le CNC publie certaines années arrondies à l'unité (toutes les valeurs en 2018-2021,
    # une partie en 2022-2023). Un tableau année × mesure où au moins 40 % des valeurs sont
    # entières est traité comme arrondi à l'unité (avant 2018 et après 2023 : 20 % au plus).
    part_entiers = oc.groupby(["annee", "mesure"])["part"].transform(lambda s: (s.round(6) % 1 == 0).mean())
    oc["arrondi_unite"] = part_entiers >= 0.4
    return oc[["annee", "regime", "mesure", "genre", "part", "arrondi_unite"]]


def charger_ina(dossier: Path = DOSSIER_INA) -> duckdb.DuckDBPyConnection:
    """CSV INA (sans en-tête, Latin-1) → vue DuckDB `ina` (jour, chaine, theme, nb_sujets, duree_s)."""
    fichiers = sorted(dossier.glob("*.csv"))
    if len(fichiers) != 1:
        raise FileNotFoundError(f"un seul CSV INA attendu dans {dossier}, trouvé {len(fichiers)}")
    con = duckdb.connect()
    con.execute(f"""
        CREATE VIEW ina AS
        SELECT strptime(column0, '%d/%m/%Y')::DATE AS jour,
               column1                          AS chaine,
               column3                          AS theme,
               column4::INTEGER                 AS nb_sujets,
               column5::INTEGER                 AS duree_s
        FROM read_csv('{fichiers[0].as_posix()}', delim=';', header=false,
                      encoding='latin-1', all_varchar=true)
    """)
    return con


def ina_volumes_annuels(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Volume quotidien moyen des sujets de JT du soir, par chaîne et par année.

    La moyenne est calculée sur les jours couverts : les jours absents du fichier
    (grèves, lacunes d'archivage, mois manquant de 2015) ne tirent pas la moyenne vers le bas.
    """
    return con.sql("""
        WITH par_jour AS (
            SELECT chaine, jour, sum(nb_sujets) AS sujets, sum(duree_s) / 60.0 AS minutes
            FROM ina GROUP BY chaine, jour
        )
        SELECT year(jour)::BIGINT AS annee, chaine,
               count(*)              AS jours_couverts,
               avg(sujets)           AS sujets_par_jour,
               avg(minutes)          AS minutes_par_jour
        FROM par_jour
        GROUP BY ALL
        ORDER BY annee, chaine
    """).df()
