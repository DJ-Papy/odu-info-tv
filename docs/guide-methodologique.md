# Guide méthodologique complet — Projet ODU Saison 4

## « La grande inversion : quand l'information recule dans l'offre télévisuelle mais pas dans la demande des Français »

*Version 1.0 — Février 2026*
*Destinataires : médias, associations, gouvernement, data.gouv.fr*

---

## Table des matières

1. [Problématique et périmètre](#1-problématique-et-périmètre)
2. [Inventaire des données sources](#2-inventaire-des-données-sources)
3. [Méthodologie de nettoyage](#3-méthodologie-de-nettoyage)
4. [Méthodes de calcul et indicateurs](#4-méthodes-de-calcul-et-indicateurs)
5. [Stack technique open source](#5-stack-technique-open-source)
6. [Architecture du dashboard](#6-architecture-du-dashboard)
7. [Procédure pas-à-pas](#7-procédure-pas-à-pas)
8. [Points de vigilance méthodologiques](#8-points-de-vigilance-méthodologiques)
9. [Livrables attendus](#9-livrables-attendus)

---

## 1. Problématique et périmètre

### 1.1 Problématique retenue

**Comment expliquer que la part des journaux télévisés dans l'offre des chaînes ait été divisée par deux en 25 ans (5.7% → 2.2%), alors que leur part dans la consommation effective reste disproportionnellement élevée (14.4% → 11.6%) — révélant un public qui demande davantage d'information que ce que les chaînes lui proposent ?**

### 1.2 Adaptation au public institutionnel

Le projet s'adresse à trois catégories de destinataires qui ont des attentes spécifiques :

| Destinataire | Ce qu'il attend | Comment y répondre |
|---|---|---|
| **Médias** (chaînes, CSA/Arcom) | Des données factuelles sur leur propre programmation, des benchmarks entre chaînes | Fournir des tableaux comparatifs chaîne par chaîne, des séries temporelles exportables |
| **Associations** (éducation aux médias, citoyenneté) | Un récit compréhensible sur l'accès à l'information des Français, des visualisations pédagogiques | Dashboard interactif avec filtres simples, légendes explicites, résumés en langage non-technique |
| **Gouvernement** (data.gouv.fr, ministère de la Culture) | Des datasets nettoyés et documentés en open data, une méthodologie reproductible | Fichiers CSV/Parquet conformes aux standards Frictionless Data, métadonnées DCAT |

### 1.3 Périmètre temporel

- **Fenêtre d'analyse principale** : 2000–2020 (intersection INA × Audience × Financement)
- **Fenêtre étendue** : 1998–2024 (Audience TV seule, pour le contexte long)
- **Année exclue de certaines analyses** : 2020 (effet COVID à traiter séparément comme cas d'étude)

### 1.4 Périmètre géographique et sectoriel

- France métropolitaine
- Télévision hertzienne gratuite (chaînes nationales)
- Hors radio, presse écrite, web natif

---

## 2. Inventaire des données sources

### 2.1 Source principale : INA Baromètre JT TV

| Caractéristique | Valeur |
|---|---|
| **Fichier** | `ina-barometre-jt-tv-donnees-quotidiennes-2000-2020-nbre-sujets-durees-202410.csv` |
| **Producteur** | INA (Institut National de l'Audiovisuel) |
| **Licence** | Licence Ouverte / Open Licence Etalab 2.0 |
| **Taille** | 9.8 Mo, 268 424 lignes |
| **Granularité** | Quotidienne (1 ligne = 1 date × 1 chaîne × 1 thème) |
| **Période** | 02/01/2000 → 31/12/2020 (7 635 jours uniques) |
| **Encodage** | Latin-1 (ISO 8859-1) |
| **Séparateur** | Point-virgule (;) |
| **En-tête** | Absent — la première ligne est déjà de la donnée |

**Structure des colonnes :**

| Position | Nom attribué | Type | Description | Exemple |
|---|---|---|---|---|
| 1 | `date` | string (dd/mm/yyyy) | Date de diffusion du JT | 02/01/2000 |
| 2 | `chaine` | string | Chaîne de télévision | France 3 |
| 3 | *(vide)* | — | Colonne toujours vide, à supprimer | NaN |
| 4 | `theme` | string | Thème du ou des sujets | Catastrophes |
| 5 | `nb_sujets` | integer | Nombre de sujets sur ce thème ce jour | 2 |
| 6 | `duree_sec` | integer | Durée cumulée en secondes | 235 |

**Chaînes couvertes (5)** : TF1, France 2, France 3, M6, Arte

**Thèmes couverts (14)** :
Catastrophes, Culture-loisirs, Economie, Education, Environnement, Faits divers, Histoire-hommages, International, Justice, Politique France, Santé, Sciences et techniques, Société, Sport

**Statistiques clés** :
- Total sujets cumulés : 586 438
- Chaîne avec le plus de sujets : France 2 (157 628)
- Thème dominant : Société (108 039 sujets, 18.4%)
- Durée moyenne par sujet : 89 sec (2000) → 105 sec (2020)

### 2.2 Source structurelle : Audience de la télévision

| Caractéristique | Valeur |
|---|---|
| **Fichier** | `Audience_de_la_télévision.xlsx` |
| **Producteur** | Médiamétrie (Médiamat) |
| **Mise à jour** | Mars 2025 |
| **Format** | Excel multi-onglets (7 onglets) |

**Onglets utilisés dans ce projet :**

| Onglet | Contenu | Période | Rôle dans le projet |
|---|---|---|---|
| `O&C` | Structure de l'offre ET de la consommation par genre (%) | 1998–2024 | **CENTRAL** — l'écart offre/demande |
| `PartdAudience` | Parts d'audience de 27 chaînes (%) | 1989–2023 | Montée de l'info continue |
| `DuréeEcoute1` | Durée d'écoute quotidienne par cible et par âge | 1998–2023 | Contexte sociologique |
| `TopAudiences` | Meilleures audiences par genre | 2010–2024 | Enrichissement |

**Détail de l'onglet O&C (le plus important) :**

Cet onglet contient DEUX tableaux distincts empilés verticalement :
- **Lignes 7–17** : Structure de l'OFFRE TV par genre (%) — ce que les chaînes diffusent
- **Lignes 22–32** : Structure de la CONSOMMATION TV par genre (%) — ce que les gens regardent

Genres mesurés (10) : films, fictions TV, jeux, variétés, journaux télévisés, magazines et documentaires, sport, émissions jeunesse, publicité, autres

**⚠️ Rupture méthodologique 2011** : avant 2011, seules les 6 chaînes historiques (TF1, F2, F3, F5, M6, Arte). À partir de 2011, intégration progressive des chaînes TNT (jusqu'à 27 chaînes). Cela crée un saut visible dans les séries — à documenter impérativement.

### 2.3 Source contextuelle : Financement de la télévision

| Caractéristique | Valeur |
|---|---|
| **Fichier** | `Financement_de_la_télévision.xls` |
| **Producteur** | IREP, entreprises, CSA |
| **Mise à jour** | Mai 2021 |
| **Format** | Excel ancien (.xls) |

**Onglet utilisé : `publicité`**
- Recettes publicitaires nettes des chaînes TV (en M€)
- Période : 2000–2020
- 21 valeurs annuelles
- Plage : 2 866 M€ (2001) → 3 617 M€ (2007) → 3 027 M€ (2020)

### 2.4 Sources d'enrichissement

| Fichier | Producteur | Période | Usage dans le projet |
|---|---|---|---|
| `Consommation_VàD.xlsx` | CNC / AQOA | 2007–2024 | Contextualiser la migration vers la SVOD |
| `Télévision_de_rattrapage.xlsx` | NPA / GfK | 2010–2022 | Montée du replay comme mode alternatif |
| `Films_à_la_télévision_données_statistiques.xlsx` | CNC / Arcom | 1990–2024 | Volume de films diffusés par chaîne |
| `Films_les_plus_diffusés_à_la_télévision.xlsx` | CNC / Arcom | 1957–2024 | Classements, nationalité des films |
| `Programmes_télévisuels.xlsx` | CNC / CSA | 1998–2011 | ⚠️ Obsolète, historique uniquement |

---

## 3. Méthodologie de nettoyage

### 3.1 Nettoyage du CSV INA

```python
import pandas as pd

# --- ÉTAPE 1 : Chargement ---
# Le fichier n'a PAS d'en-tête. Encodage Latin-1. Séparateur ;
df = pd.read_csv(
    "ina-barometre-jt-tv-donnees-quotidiennes-2000-2020.csv",
    encoding='latin-1',
    sep=';',
    header=None,
    names=['date', 'chaine', 'col_vide', 'theme', 'nb_sujets', 'duree_sec']
)

# --- ÉTAPE 2 : Suppression de la colonne vide ---
df = df.drop('col_vide', axis=1)

# --- ÉTAPE 3 : Conversion de la date ---
df['date'] = pd.to_datetime(df['date'], format='%d/%m/%Y')

# --- ÉTAPE 4 : Extraction des dimensions temporelles ---
df['annee'] = df['date'].dt.year
df['mois'] = df['date'].dt.month
df['jour_semaine'] = df['date'].dt.day_name()

# --- ÉTAPE 5 : Vérifications de qualité ---
assert df['nb_sujets'].min() >= 0, "Nombre de sujets négatif détecté"
assert df['duree_sec'].min() >= 0, "Durée négative détectée"
assert df['chaine'].nunique() == 5, f"Nombre de chaînes inattendu: {df['chaine'].nunique()}"
assert df['theme'].nunique() == 14, f"Nombre de thèmes inattendu: {df['theme'].nunique()}"
assert df.isnull().sum().sum() == 0, "Valeurs manquantes détectées"

# --- ÉTAPE 6 : Typage ---
df['nb_sujets'] = df['nb_sujets'].astype('int32')
df['duree_sec'] = df['duree_sec'].astype('int32')
df['chaine'] = df['chaine'].astype('category')
df['theme'] = df['theme'].astype('category')

# --- RÉSULTAT ---
# 268 424 lignes, 8 colonnes, 0 valeurs manquantes
# Prêt pour l'analyse
```

**Points de vigilance INA :**
- Aucune valeur manquante dans le jeu de données
- La granularité est date × chaîne × thème : un jour avec 14 thèmes sur 5 chaînes = jusqu'à 70 lignes
- Les sujets ne sont PAS individuels (on a un compteur agrégé par jour/chaîne/thème)
- Impossible de reconstruire des sujets individuels

### 3.2 Nettoyage de l'onglet O&C (Audience TV)

```python
# --- ÉTAPE 1 : Chargement brut ---
df_raw = pd.read_excel("Audience_de_la_télévision.xlsx", sheet_name="O&C", header=None)

# --- ÉTAPE 2 : Extraction des années (ligne 6, colonnes 1-27) ---
years = [int(x) for x in df_raw.iloc[6, 1:28].dropna().tolist()]
# Résultat : [1998, 1999, ..., 2024] → 27 années

# --- ÉTAPE 3 : Extraction de l'OFFRE (lignes 7-16) ---
offre = {}
for idx in range(7, 17):  # 10 genres
    genre = str(df_raw.iloc[idx, 0]).strip()
    values = [float(x) for x in df_raw.iloc[idx, 1:28].tolist()]
    offre[genre] = dict(zip(years, values))

df_offre = pd.DataFrame(offre, index=years)
df_offre.index.name = 'annee'

# --- ÉTAPE 4 : Extraction de la CONSOMMATION (lignes 22-31) ---
conso = {}
for idx in range(22, 32):  # mêmes 10 genres
    genre = str(df_raw.iloc[idx, 0]).strip()
    values = [float(x) for x in df_raw.iloc[idx, 1:28].tolist()]
    conso[genre] = dict(zip(years, values))

df_conso = pd.DataFrame(conso, index=years)
df_conso.index.name = 'annee'

# --- ÉTAPE 5 : Vérification des totaux ---
# Chaque année doit sommer à 100%
assert (df_offre.sum(axis=1).round(0) == 100).all(), "Totaux offre ≠ 100%"
assert (df_conso.sum(axis=1).round(0) == 100).all(), "Totaux conso ≠ 100%"

# --- RÉSULTAT ---
# df_offre : 27 lignes × 10 colonnes (% de l'offre)
# df_conso : 27 lignes × 10 colonnes (% de la consommation)
```

**⚠️ Le header_row n'est pas fixe.** La ligne contenant les années varie selon les onglets. Toujours vérifier visuellement avant de coder le parsing.

### 3.3 Nettoyage des parts d'audience (chaînes info)

```python
df_pa = pd.read_excel("Audience_de_la_télévision.xlsx",
                       sheet_name="PartdAudience", header=None)

# Ligne 6 = noms des chaînes
# Lignes 7+ = années et valeurs

# Problème : certaines valeurs sont '-' (chaîne pas encore mesurée) ou 'nd' (non disponible)
# Solution : remplacer par NaN
import numpy as np

for col in df_pa.columns[1:]:
    df_pa[col] = pd.to_numeric(df_pa[col], errors='coerce')
    # 'errors=coerce' transforme '-', 'nd', etc. en NaN automatiquement
```

### 3.4 Nettoyage de la durée d'écoute

```python
# Le format de durée change au cours du fichier :
# - Avant 2021 : datetime.timedelta (3:07:00) ou hh:mm:ss
# - Après 2021 : string avec apostrophe (3h41', 2h37')

def parse_duree_to_minutes(val):
    """Convertir toute durée en minutes (float)."""
    if pd.isna(val) or val == '-' or val == 'nd':
        return None
    if isinstance(val, str):
        # Format "3h41'" ou "1h10'"
        import re
        m = re.match(r"(\d+)h(\d+)'?", val)
        if m:
            return int(m.group(1)) * 60 + int(m.group(2))
    if hasattr(val, 'total_seconds'):
        # timedelta
        return val.total_seconds() / 60
    if isinstance(val, str) and ':' in val:
        # Format "3:07:00"
        parts = val.split(':')
        return int(parts[0]) * 60 + int(parts[1]) + int(parts[2]) / 60
    return None
```

### 3.5 Nettoyage du financement (.xls)

```python
# Attention : format ancien .xls (pas .xlsx)
# openpyxl ne le lit pas → pandas utilise xlrd automatiquement
# Si erreur, installer : pip install xlrd

df_fin = pd.read_excel("Financement_de_la_télévision.xls",
                        sheet_name="publicité", header=None)

# Structure : ligne 7+, colonne 0 = année, colonne 1 = montant en M€
pub_data = {}
for idx in range(7, 28):
    row = df_fin.iloc[idx].dropna().tolist()
    if len(row) >= 2:
        pub_data[int(row[0])] = int(row[1])
```

---

## 4. Méthodes de calcul et indicateurs

### 4.1 Indicateur central : l'écart offre/demande (EOD)

**Définition** : pour chaque genre `g` et chaque année `t` :

```
EOD(g, t) = Consommation(g, t) - Offre(g, t)
```

Où :
- `Consommation(g, t)` = % du temps d'écoute consacré au genre g en année t
- `Offre(g, t)` = % du temps d'antenne consacré au genre g en année t

**Interprétation** :
- `EOD > 0` → **Demande excédentaire** : les téléspectateurs regardent plus de ce genre que ce que les chaînes proposent (cas des JT)
- `EOD < 0` → **Suroffre** : les chaînes diffusent plus de ce genre que ce que les gens consomment (cas des magazines)
- `EOD ≈ 0` → Équilibre offre/demande

**Calcul en Python** :

```python
df_ecart = df_conso - df_offre
# Chaque cellule = Conso% - Offre% pour ce genre et cette année
```

**Résultats clés (2024)** :
| Genre | EOD 2024 | Interprétation |
|---|---|---|
| Journaux télévisés | **+9.4 pts** | Plus forte demande non satisfaite |
| Jeux | +6.2 pts | Forte demande |
| Films | +1.7 pts | Léger excédent |
| Fictions TV | +0.5 pts | Équilibré |
| Sport | +5.2 pts | Demande, surtout années de compétition |
| Magazines et docs | **−10.3 pts** | Plus forte suroffre |
| Publicité | 0 pts | Consommation = offre (pas de choix) |

### 4.2 Ratio de surperformance (RS)

**Définition** : combien de fois un genre est-il plus regardé que proposé ?

```
RS(g, t) = Consommation(g, t) / Offre(g, t)
```

**Interprétation** :
- `RS = 1` → parfait équilibre
- `RS > 1` → le genre surperforme (les gens en veulent plus)
- `RS < 1` → le genre sous-performe (les gens en veulent moins)

**Résultat clé** : en 2024, RS des JT = 11.6 / 2.2 = **5.3×**. Les téléspectateurs consomment 5.3 fois plus de JT que ce que les chaînes leur offrent. Aucun autre genre n'approche ce ratio.

### 4.3 Évolution thématique INA (parts relatives)

**Définition** : pour chaque thème `th` et chaque année `t` :

```
Part(th, t) = Σ nb_sujets(th, t, toutes chaînes) / Σ nb_sujets(tous thèmes, t, toutes chaînes) × 100
```

**Calcul en Python** :

```python
# Pivot : lignes = années, colonnes = thèmes, valeurs = somme des sujets
pivot = df.groupby(['annee', 'theme'])['nb_sujets'].sum().unstack(fill_value=0)

# Conversion en % (chaque année somme à 100%)
pivot_pct = pivot.div(pivot.sum(axis=1), axis=0) * 100
```

**Variantes** :
- Par chaîne : ajouter un `groupby` sur `chaine` avant le pivot
- Par durée au lieu du nombre de sujets : remplacer `'nb_sujets'` par `'duree_sec'`
- Durée moyenne par sujet : `df.groupby('annee').apply(lambda x: x['duree_sec'].sum() / x['nb_sujets'].sum())`

### 4.4 Audience cumulée de l'info continue

**Définition** :

```
AudienceInfoContinue(t) = BFMTV(t) + CNews(t) + LCI(t) + Franceinfo(t)
```

Attention : LCI n'est mesurée qu'à partir de 2016, Franceinfo de 2017. Les NaN doivent être traités comme 0 (chaîne non encore lancée/mesurée).

### 4.5 Recettes publicitaires en euros constants

**Méthode** : pour comparer les recettes pub dans le temps, il faut déflater.

```python
# Indice des prix à la consommation (INSEE), base 2020 = 100
# Valeurs approximatives pour les années clés :
ipc = {2000: 80.2, 2005: 87.5, 2010: 93.3, 2015: 97.2, 2020: 100.0}

# Recettes en euros constants 2020
pub_constant = {y: pub_data[y] * 100 / ipc[y] for y in pub_data if y in ipc}
# Résultat : ~3 800 M€ en 2000 vs 3 027 M€ en 2020 → baisse réelle de ~20%
```

---

## 5. Stack technique open source

### 5.1 Outils recommandés (tous gratuits et open source)

| Outil | Version | Rôle | Licence |
|---|---|---|---|
| **Python** | 3.10+ | Langage principal | PSF |
| **pandas** | 2.0+ | Manipulation de données | BSD-3 |
| **Jupyter Lab** | 4.0+ | Exploration et notebooks | BSD-3 |
| **Plotly** | 5.0+ | Visualisations interactives | MIT |
| **Dash** | 2.0+ (par Plotly) | Framework de dashboard web | MIT |
| **DuckDB** | 0.9+ | Requêtes SQL sur CSV/Parquet | MIT |
| **openpyxl** | 3.1+ | Lecture des .xlsx | MIT |
| **xlrd** | 2.0+ | Lecture des .xls anciens | BSD |
| **Frictionless** | 5.0+ | Validation et métadonnées | MIT |
| **Quarto** | 1.4+ | Rapport reproductible | GPL-2 |
| **Git** | 2.40+ | Versioning du code | GPL-2 |

### 5.2 Installation

```bash
# Créer un environnement virtuel
python -m venv odu-env
source odu-env/bin/activate  # Linux/Mac
# odu-env\Scripts\activate   # Windows

# Installer les dépendances
pip install pandas jupyter plotly dash duckdb openpyxl xlrd frictionless

# Optionnel mais recommandé
pip install pyarrow  # pour le format Parquet (export optimisé)
pip install kaleido  # pour exporter les graphiques Plotly en images statiques
```

### 5.3 Pourquoi Dash (et pas Streamlit, Superset, etc.) ?

| Critère | Dash | Streamlit | Apache Superset |
|---|---|---|---|
| 100% Python | ✅ | ✅ | ❌ (setup complexe) |
| Contrôle du design | ✅ Total | ⚠️ Limité | ⚠️ Limité |
| Export statique | ✅ Kaleido | ❌ | ✅ |
| Hébergement gratuit | ✅ Render, Railway | ✅ Streamlit Cloud | ❌ |
| Adapté au public institutionnel | ✅ Sobre et professionnel | ⚠️ Look « prototype » | ✅ |
| Courbe d'apprentissage | Moyenne | Faible | Élevée |

**Alternatives acceptables** :
- **Streamlit** : si tu veux un prototype rapide (moins de contrôle visuel mais plus rapide à coder)
- **Observable / Evidence** : si tu es à l'aise en JavaScript (rendu très éditorial)
- **Quarto + Plotly** : si tu préfères un rapport interactif plutôt qu'une app web

---

## 6. Architecture du dashboard

### 6.1 Structure en 4 vues

```
┌─────────────────────────────────────────────────────────────┐
│                    BARRE DE NAVIGATION                       │
│  [Vue 1: Le Paradoxe] [Vue 2: Thèmes JT] [Vue 3: Contexte] │
│  [Vue 4: Données ouvertes]                                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  FILTRES GLOBAUX :                                           │
│  [Période : 2000 ——————— 2020]  [Chaîne : Toutes ▼]        │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  CONTENU DE LA VUE SÉLECTIONNÉE                              │
│  (graphiques interactifs + textes de contexte)               │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│  SOURCES : Médiamétrie, INA, CNC, IREP | Licence Ouverte    │
│  Méthodologie complète disponible | data.gouv.fr             │
└─────────────────────────────────────────────────────────────┘
```

### 6.2 Vue 1 : Le Paradoxe offre/demande

**Graphiques à produire :**

1. **Dual-line chart** (Plotly `go.Scatter`) : Offre JT vs Consommation JT (1998–2024)
   - Axe Y : % de la grille / % du temps d'écoute
   - Zone colorée entre les deux courbes = demande non satisfaite
   - Source : Audience TV, onglet O&C

2. **Bar chart horizontal** : EOD par genre pour l'année sélectionnée
   - Barres rouges (demande > offre) et bleues (offre > demande)
   - Tri par valeur absolue
   - Source : Audience TV, onglet O&C

3. **Heatmap** : EOD par genre × année (1998–2024)
   - Couleur : rouge = demande excédentaire, bleu = suroffre
   - Source : Audience TV, onglet O&C

4. **KPI cards** : RS des JT en 2024 (×5.3), EOD en 2024 (+9.4), variation vs 1998

### 6.3 Vue 2 : Thèmes des JT (INA)

**Graphiques à produire :**

1. **Stacked area chart** : Parts de chaque thème dans les JT (2000–2020)
   - 14 thèmes, regroupables (info dure vs info soft)
   - Filtrable par chaîne
   - Source : INA CSV

2. **Small multiples** (facettes) : un sparkline par thème, pour voir la tendance de chacun
   - Source : INA CSV

3. **Barbell chart** : comparaison 2000 vs 2020 pour chaque thème
   - Point gauche = % en 2000, point droit = % en 2020, ligne entre
   - Tri par ampleur du changement
   - Source : INA CSV

4. **Line chart** : Durée moyenne par sujet par an (89 → 105 sec)
   - Source : INA CSV

### 6.4 Vue 3 : Contexte (info continue, financement, numérique)

**Graphiques à produire :**

1. **Multi-line chart** : Parts d'audience des chaînes info (BFMTV, CNews, LCI, Franceinfo)
   - Source : Audience TV, onglet PartdAudience

2. **Line chart** : Recettes publicitaires TV (M€ courants et constants)
   - Source : Financement TV

3. **Area chart** : CA SVOD vs paiement à l'acte (2010–2024)
   - Source : VàD

### 6.5 Vue 4 : Données ouvertes

- Lien de téléchargement des datasets nettoyés (CSV + Parquet)
- Dictionnaire de données interactif
- Lien vers le dépôt Git et la documentation Frictionless

### 6.6 Code minimal Dash (squelette)

```python
import dash
from dash import dcc, html, callback, Input, Output
import plotly.graph_objects as go
import pandas as pd

app = dash.Dash(__name__, title="Les Français face à l'information — ODU S4")

app.layout = html.Div([
    # Navigation
    dcc.Tabs(id='tabs', value='paradox', children=[
        dcc.Tab(label='Le Paradoxe', value='paradox'),
        dcc.Tab(label='Thèmes JT', value='themes'),
        dcc.Tab(label='Contexte', value='context'),
        dcc.Tab(label='Données ouvertes', value='opendata'),
    ]),

    # Filtres
    html.Div([
        dcc.RangeSlider(id='year-range', min=1998, max=2024,
                        value=[2000, 2020], marks={y: str(y) for y in range(1998, 2025, 2)}),
    ]),

    # Contenu dynamique
    html.Div(id='tab-content'),

    # Footer
    html.Footer("Sources : Médiamétrie, INA, CNC, IREP | Licence Ouverte Etalab 2.0")
])

@callback(Output('tab-content', 'children'), Input('tabs', 'value'))
def render_tab(tab):
    if tab == 'paradox':
        return build_paradox_view()
    elif tab == 'themes':
        return build_themes_view()
    # ...

def build_paradox_view():
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=conso_jt, name="Consommation JT",
                              line=dict(color='#c62828', width=3)))
    fig.add_trace(go.Scatter(x=years, y=offre_jt, name="Offre JT",
                              line=dict(color='#c62828', width=2, dash='dash')))
    fig.update_layout(
        title="Part des journaux télévisés : offre vs consommation",
        yaxis_title="% de la grille / du temps d'écoute",
        template="plotly_white"
    )
    return dcc.Graph(figure=fig)

if __name__ == '__main__':
    app.run(debug=True)
```

---

## 7. Procédure pas-à-pas

### Phase 1 : Préparation (jours 1–2)

1. Installer Python 3.10+ et créer l'environnement virtuel
2. Installer toutes les dépendances (cf. section 5.2)
3. Créer un dépôt Git : `git init odu-info-tv`
4. Organiser l'arborescence :

```
odu-info-tv/
├── data/
│   ├── raw/           ← fichiers originaux (jamais modifiés)
│   ├── clean/         ← fichiers nettoyés (CSV, Parquet)
│   └── metadata/      ← fichiers datapackage.json
├── notebooks/
│   ├── 01_exploration.ipynb
│   ├── 02_nettoyage.ipynb
│   ├── 03_analyse.ipynb
│   └── 04_visualisations.ipynb
├── dashboard/
│   ├── app.py         ← application Dash
│   ├── assets/        ← CSS, images
│   └── data/          ← données pré-calculées pour le dashboard
├── docs/
│   ├── rapport.qmd    ← rapport Quarto
│   └── dictionnaire.md
├── requirements.txt
└── README.md
```

### Phase 2 : Nettoyage et validation (jours 3–5)

1. Exécuter les scripts de nettoyage (section 3) dans `02_nettoyage.ipynb`
2. Exporter les données nettoyées :

```python
# CSV (universel, lisible par tous)
df_ina_clean.to_csv("data/clean/ina_jt_2000_2020.csv", index=False, encoding='utf-8')
df_offre.to_csv("data/clean/offre_genre_1998_2024.csv", encoding='utf-8')
df_conso.to_csv("data/clean/conso_genre_1998_2024.csv", encoding='utf-8')

# Parquet (optimisé pour l'analyse)
df_ina_clean.to_parquet("data/clean/ina_jt_2000_2020.parquet")
```

3. Documenter avec Frictionless :

```python
from frictionless import Resource, describe

resource = describe("data/clean/ina_jt_2000_2020.csv")
resource.schema.fields[0].description = "Date de diffusion du journal télévisé"
resource.schema.fields[1].description = "Chaîne de télévision (TF1, France 2, France 3, M6, Arte)"
# ... compléter pour chaque champ
resource.to_yaml("data/metadata/ina_jt.resource.yaml")
```

### Phase 3 : Analyse et calcul des indicateurs (jours 6–8)

1. Calculer EOD et RS pour tous les genres (section 4.1 et 4.2)
2. Calculer les parts thématiques INA (section 4.3)
3. Calculer l'audience cumulée info continue (section 4.4)
4. Déflater les recettes pub (section 4.5)
5. Identifier les 3 résultats clés à mettre en avant

### Phase 4 : Construction du dashboard (jours 9–14)

1. Pré-calculer toutes les données nécessaires dans des JSON/CSV légers
2. Coder les 4 vues Dash (section 6)
3. Ajouter les filtres interactifs (période, chaîne)
4. Soigner les textes d'accompagnement (chaque graphique a une légende contextuelle)
5. Tester sur différents écrans

### Phase 5 : Publication et documentation (jours 15–17)

1. Rédiger le rapport Quarto (ou Word)
2. Publier les datasets nettoyés sur data.gouv.fr
3. Héberger le dashboard (Render, Railway, ou GitHub Pages pour statique)
4. Finaliser le README et le dictionnaire de données

---

## 8. Points de vigilance méthodologiques

### 8.1 La rupture de 2011 dans les données Médiamétrie

En 2011, le périmètre des chaînes mesurées passe de 6 chaînes historiques à l'ensemble des chaînes TNT gratuites. Cela affecte les pourcentages de l'onglet O&C :
- La part des JT dans l'offre chute brutalement de 5.2% (2010) à 2.3% (2011)
- Ce n'est PAS parce qu'il y a moins de JT, mais parce que le dénominateur a explosé (beaucoup plus de chaînes = beaucoup plus d'heures totales)

**Comment le traiter** :
- Documenter la rupture explicitement dans chaque graphique (annotation verticale)
- Proposer deux lectures : 1998–2010 (périmètre historique) et 2011–2024 (périmètre élargi)
- Ne JAMAIS lisser la série sans avertissement

### 8.2 L'année 2020 (COVID)

2020 est un outlier massif :
- Santé passe de 3.3% à 36.5% des sujets INA
- Consommation JT bondit de 9.5% à 14%
- Durée d'écoute TV augmente de 18 minutes/jour

**Comment le traiter** :
- Inclure 2020 dans les séries mais le signaler visuellement
- Proposer des analyses « hors 2020 » pour les tendances de fond
- Utiliser 2020 comme cas d'étude du « réflexe info en temps de crise »

### 8.3 Données agrégées vs données granulaires

Les fichiers Excel (Audience, VàD, Financement) sont des STATISTIQUES AGRÉGÉES, pas des données brutes. On ne peut pas :
- Recalculer les pourcentages à partir de données individuelles
- Vérifier la méthodologie de calcul
- Croiser au niveau individuel (il n'y a pas de téléspectateur individuel)

Seul le CSV INA est un dataset granulaire (quotidien).

**Implication** : les croisements entre sources sont toujours des JUXTAPOSITIONS de séries temporelles, jamais des jointures au sens base de données. Il faut être transparent sur cette limite.

### 8.4 Couverture temporelle hétérogène

| Source | Début | Fin | Fenêtre commune (avec INA) |
|---|---|---|---|
| INA CSV | 2000 | 2020 | — |
| Audience O&C | 1998 | 2024 | 2000–2020 |
| Audience PartdAudience | 1989 | 2023 | 2000–2020 |
| Financement pub | 2000 | 2020 | 2000–2020 ✅ |
| VàD | 2007 | 2024 | 2007–2020 |
| Replay | 2010 | 2022 | 2010–2020 |
| Films TV | 1990 | 2024 | 2000–2020 |
| Programmes TV | 1998 | 2011 | 2000–2011 ⚠️ |

La fenêtre commune maximale est **2000–2020**, imposée par le CSV INA.

### 8.5 Absence de données qualitatives

Les données disponibles mesurent le COMBIEN (combien de sujets, combien de temps, quelle part d'audience) mais pas le COMMENT ni le POURQUOI. Le projet ne peut pas répondre à :
- La qualité du traitement journalistique s'est-elle dégradée ?
- Les sujets sont-ils devenus plus sensationnalistes ?
- Le public est-il satisfait de ce qu'il regarde ?

Ces limites doivent être assumées explicitement dans le rapport.

---

## 9. Livrables attendus

### 9.1 Pour data.gouv.fr (obligation ODU)

| Livrable | Format | Description |
|---|---|---|
| Dataset INA nettoyé | CSV UTF-8 + Parquet | 268K lignes, colonnes typées, documentation complète |
| Dataset Offre/Consommation | CSV UTF-8 | 27 lignes × 10 genres, offre et conso séparés |
| Dataset Écart offre/demande | CSV UTF-8 | Indicateur EOD calculé, 27 lignes × 10 genres |
| Métadonnées | datapackage.json | Standard Frictionless Data, conforme DCAT |
| Dictionnaire de données | Markdown | Description de chaque champ, type, unité, source |

### 9.2 Pour le public institutionnel

| Livrable | Format | Description |
|---|---|---|
| Dashboard interactif | Application web (Dash) | 4 vues, filtres, graphiques interactifs |
| Rapport analytique | PDF (via Quarto) ou DOCX | 15-20 pages, problématique, méthode, résultats, recommandations |
| Résumé exécutif | 1 page | Pour décideurs, 3 chiffres clés + 1 graphique |

### 9.3 Pour la reproductibilité

| Livrable | Format | Description |
|---|---|---|
| Code source complet | Dépôt Git | Notebooks, scripts, app Dash |
| requirements.txt | Texte | Toutes les dépendances avec versions |
| README | Markdown | Instructions d'installation et d'exécution |

---

## Annexe A : Cheat sheet des commandes

```bash
# Lancer Jupyter Lab
jupyter lab

# Lancer le dashboard Dash
cd dashboard && python app.py
# → Ouvrir http://localhost:8050

# Exporter un graphique Plotly en image
fig.write_image("exports/paradoxe_offre_demande.png", width=1200, height=600, scale=2)

# Valider un dataset avec Frictionless
frictionless validate data/clean/ina_jt_2000_2020.csv

# Générer le rapport Quarto
quarto render docs/rapport.qmd --to pdf
```

## Annexe B : Palette de couleurs recommandée

Pour un rendu institutionnel sobre et accessible :

| Usage | Couleur | Hex |
|---|---|---|
| JT / Info (accent principal) | Rouge foncé | `#C62828` |
| Magazines & docs | Bleu | `#1565C0` |
| Info continue (BFMTV, etc.) | Vert foncé | `#2E7D32` |
| Fiction | Violet | `#6A1B9A` |
| Économie / Financement | Orange | `#E65100` |
| Texte principal | Anthracite | `#212121` |
| Fond | Blanc cassé | `#FAFAFA` |
| Grille / axes | Gris clair | `#E0E0E0` |

---

*Ce guide a été produit dans le cadre du projet Open Data University Saison 4, en partenariat avec data.gouv.fr.*

---

## Annexe C : Recommandations détaillées (v2)

### Pour les médias et l'Arcom (R1–R3)

**R1 — Intégrer l'indicateur EOD dans les bilans annuels Arcom.**
Action concrète : ajouter un tableau « EOD par genre » dans le bilan annuel. Calcul : Conso% − Offre%. Effort faible, impact élevé.

**R2 — Publier les grilles de programmation en open data (CSV machine-readable).**
Action concrète : chaque groupe publie un CSV annuel ventilation horaire par genre. L'Arcom peut en faire une obligation dans les conventions. Effort moyen, impact structurant.

**R3 — Créer un indice d'exposition à l'information par bassin d'audience.**
Action concrète : piloter sur 3 régions (Île-de-France, Bretagne, PACA) en croisant Médiamétrie local + France 3 régions → carte des « déserts informationnels ». Effort élevé, 12–18 mois.

### Pour les associations (R4–R6)

**R4 — Kit pédagogique « Ce que les JT ne montrent plus ».**
Action concrète : atelier 2h collège-lycée, comparaison JT 2002 vs 2019. Données INA et code Python fournis en open source. Effort faible.

**R5 — Baromètre citoyen de l'offre d'information.**
Action concrète : adosser 3 questions au Baromètre La Croix/Kantar : (1) suffisance des sujets internationaux, (2) choix vs défaut, (3) migration vers d'autres sources. Partenariat La Croix/Kantar.

**R6 — Dashboard en médiathèque.**
Action concrète : le mode démo gratuit et hébergé peut être projeté en atelier. Proposer au CLEMI et réseau des médiathèques départementales. Prêt à l'emploi.

### Pour le gouvernement et data.gouv.fr (R7–R9)

**R7 — Prolonger le baromètre INA au-delà de 2020.**
Action concrète : inscrire la MAJ annuelle dans la convention INA-État. Coût marginal (l'INA indexe déjà les JT quotidiennement). Impact critique pour la recherche.

**R8 — Onglet O&C séparé « info continue » chez Médiamétrie.**
Action concrète : demander à Médiamétrie de distinguer BFMTV/CNews/LCI/Franceinfo dans l'onglet O&C. Leur offre 100% info fausse le ratio global.

**R9 — Schéma de données « programmation TV » sur schema.data.gouv.fr.**
Action concrète : proposer un schéma avec les champs date, chaîne, genre, durée. Le datapackage.json de ce projet sert de point de départ. Modèle existant : schémas IRVE, DAE.

### Pour la communauté technique (R10–R11)

**R10 — Pipeline reproductible DuckDB + Quarto.**
Action concrète : `make update` recalcule EOD/RS dès que nouvelles données disponibles. Code fourni dans le dépôt Git.

**R11 — Analyse NLP sur les sous-titres INA.**
Action concrète : topic modeling + analyse de sentiment sur les closed captions archivés par l'INA. Passer de « combien » à « comment ».

---

## Annexe D : Palette DSFR (Design Système de l'État)

| Usage | Couleur | Hex |
|---|---|---|
| Bleu France (principal) | Bleu profond | `#000091` |
| Bleu France clair (surfaces) | Lavande | `#E3E3FD` |
| Rouge Marianne (accent/alerte) | Rouge vif | `#E1000F` |
| Vert Émeraude (succès) | Vert | `#00A95F` |
| Orange Terre battue (avertissement) | Orange | `#E4794A` |
| Texte principal | Quasi-noir | `#161616` |
| Texte secondaire | Gris | `#666666` |
| Bordures | Gris clair | `#E5E5E5` |
| Fond de page | Gris très clair | `#F6F6F6` |

Cette palette est alignée avec le DSFR (Design Système de l'État français) utilisé par data.gouv.fr, service-public.fr et les sites gouvernementaux. Elle garantit la cohérence visuelle avec l'écosystème institutionnel.
