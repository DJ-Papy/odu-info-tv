# La Grande Inversion — ODU Saison 4

> **Quand l'information recule dans l'offre télévisuelle mais pas dans la demande des Français**

[![Licence](https://img.shields.io/badge/licence-Etalab%202.0-blue)](https://www.etalab.gouv.fr/licence-ouverte-open-licence/)
[![Python](https://img.shields.io/badge/python-3.10%2B-green)](https://www.python.org/)
[![Dash](https://img.shields.io/badge/dash-2.x-red)](https://dash.plotly.com/)
[![data.gouv.fr](https://img.shields.io/badge/data.gouv.fr-ODU%20S4-orange)](https://www.data.gouv.fr/)

> [!WARNING]
> **Avertissement (27/11/2026) : chiffres en cours de vérification.**
> - Les valeurs **2018–2023** des séries offre / consommation par genre (fichier CNC « Audience de la télévision », onglet O&C) affichées dans le dashboard et sur la page Hugging Face n'ont pas été recalculées depuis le fichier source. Elles sont en cours de vérification.
> - La forte baisse de la part des JT dans l'offre (5,7 % → 2,2 %) s'explique pour l'essentiel par l'élargissement du périmètre de mesure en 2011 (6 chaînes historiques → chaînes de la TNT). À périmètre comparable, elle est faible (−0,5 pt entre 1998 et 2010, −0,1 pt entre 2011 et 2024). Le constat ci-dessous doit être lu avec cette limite.
> - Une version 2 corrigée est en préparation. L'état publié le 07/04/2026 est conservé sous le tag `v1.0`.

---

## Le constat

En 25 ans, la part des JT dans l'offre a ete **divisee par deux** (5.7% a 2.2%), alors que la consommation reste **disproportionnellement elevee** (14.4% a 11.6%). Les Francais regardent **x5.3 plus de JT** que ce que les chaines proposent.

| Indicateur | Valeur 2024 |
|---|---|
| Ratio consommation / offre JT | **x5.3** |
| Ecart demande - offre JT | **+9.4 points** |
| Suroffre magazines et docs | **-10.3 points** |
| Audience info continue cumulee | **8.1%** (2023) |

---

## Structure du depot

```
odu-info-tv/
├── dashboard/
│   ├── app.py                      <- Dashboard Dash (Python, mode demo integre)
│   └── assets/style.css
├── data/
│   ├── raw/                        <- Fichiers sources (non versionnes)
│   ├── clean/                      <- Datasets nettoyes (CSV UTF-8)
│   └── metadata/datapackage.json   <- Metadonnees Frictionless Data
├── docs/
│   ├── guide-methodologique.md     <- Guide complet (800+ lignes)
│   ├── ODU_S4_Rapport.docx         <- Rapport Word (20 pages, 11 recommandations)
│   └── ODU_S4_Presentation.pptx    <- PPT DSFR (9 slides)
├── archive/                        <- Prototype a donnees illustratives (ne pas reutiliser)
├── notebooks/
├── requirements.txt
├── LICENSE                         <- Etalab 2.0
└── README.md
```

---

## Installation

```bash
git clone https://github.com/DJ-Papy/odu-info-tv.git
cd odu-info-tv
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cd dashboard && python app.py
```

Ouvrir http://localhost:8050

Les fichiers sources dans data/raw/ sont optionnels. Sans eux, le dashboard se lance en **mode demo**.

---

## Dashboard (6 onglets)

| Onglet | Contenu |
|---|---|
| Le Paradoxe | Courbes offre vs demande, ecart par genre, reflexe crise |
| Themes JT | 14 themes INA filtrables, mutations 2000-2019, duree par sujet |
| Ecosysteme | Info continue, recettes pub (ME), mecanisme en 4 etapes |
| Recommandations | 11 actions concretes (R1-R11) par public cible |
| Lexique | 16 termes definis (EOD, RS, JT, TNT, Arcom, DSFR...) |
| Donnees ouvertes | Datasets, indicateurs, stack technique |

Chaque graphique inclut un encadre **Comment lire ce graphique** et un guide souris/clavier.

---

## 11 Recommandations

**R1-R3 Medias et Arcom** : indicateur EOD dans les bilans, grilles en open data, indice regional

**R4-R6 Associations** : kit pedagogique, barometre citoyen, dashboard en mediatheque

**R7-R9 Gouvernement** : prolonger INA post-2020, O&C info continue, schema data.gouv.fr

**R10-R11 Technique** : pipeline DuckDB+Quarto, NLP sur sous-titres INA

---

## Sources

| Source | Producteur | Periode |
|---|---|---|
| Barometre JT TV (268K lignes) | INA | 2000-2020 |
| Audience TV (O&C) | Mediametrie | 1998-2024 |
| Financement TV | IREP | 2000-2020 |
| Films, VaD, Replay | CNC | varie |

---

## Identite graphique

Palette **DSFR** (Design Systeme de l'Etat) :

- Bleu France `#000091`
- Rouge Marianne `#E1000F`
- Vert Emeraude `#00A95F`
- Orange Terre battue `#E4794A`

---

## Licence

[Licence Ouverte / Open Licence Etalab 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/)

---

*Projet ODU Saison 4 - data.gouv.fr*
