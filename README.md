# Les JT ont-ils perdu leur place ?

**Données du CNC, de l'INA et de l'Arcom, de 1998 à 2025**
Projet personnel. Il prolonge un travail réalisé en 2026 pour le défi « Les Françaises et Français face à
l'information » de l'Open Data University (saison 4, data.gouv.fr), dont la v1 était le livrable.

[![Licence](https://img.shields.io/badge/licence-Licence%20Ouverte%202.0-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-green)](requirements.txt)
[![Tests](https://img.shields.io/badge/tests-pytest-success)](tests/)

## Le constat

| Question | Réponse courte | Données |
|---|---|---|
| **Q1.** À périmètre comparable, la place des JT dans l'offre a-t-elle reculé ? | **Non.** 5,7 % → 5,2 % entre 1998 et 2010, quasi stable depuis 2011. La « division par deux » vient du passage de 6 chaînes à la TNT en 2011. Les JT du soir diffusent même un peu plus de minutes de sujets qu'en 2000 (117 contre 112 par jour). | CNC, INA |
| **Q2.** Les JT se ressemblent-ils de plus en plus ? | **Non**, ils se différencient légèrement (surtout Arte). Les faits divers ont monté jusqu'en 2011–2013 puis reculé : pas de hausse continue. | INA |
| **Q3.** Sont-ils moins regardés ? | Stables jusqu'en 2010, en baisse de 2011 à 2017, plus haut depuis 2018. C'est le genre au meilleur rendement d'audience chaque année. | CNC |
| **Q4.** Comment les Français disent-ils s'informer ? | La télévision reste le premier moyen (63 % chaque jour en 2025), mais **la fracture d'âge est nette** : 43 % des 18–24 ans s'informent chaque jour par la télévision, contre 78 % des 65 ans et plus ; 54 % des 15–24 ans préfèrent les réseaux sociaux, les plateformes ou l'IA. | Arcom |

## Livrables

Site de la v2 : **https://dj-papy.github.io/place-des-jt/** (page d'accueil, rapport, tableau de bord, tables CSV).

- **Rapport** : [en ligne](https://dj-papy.github.io/place-des-jt/rapport.html) (source : `rapport/rapport.qmd`)
- **Tableau de bord** : [en ligne](https://dj-papy.github.io/place-des-jt/tableau-de-bord.html) (source : `tableau-de-bord/index.qmd`)
- **Données produites** : [`data/clean/`](data/clean/), tables CSV prêtes à réutiliser (Licence Ouverte)
- **Archives de la v1** : [en ligne](https://dj-papy.github.io/place-des-jt/archives.html) (rapport, présentation et guide de
  la version Open Data University ; originaux dans `archive/`)

Les pages HTML ne sont pas versionnées ici : `scripts/construire_site.py` les reconstruit, et elles sont
publiées depuis la branche `gh-pages`.

Tous les chiffres du rapport et du tableau de bord sont lus dans `data/clean/` par `pipeline/chiffres.py` :
aucun n'est saisi à la main.

## Données sources

| Jeu de données (data.gouv.fr) | Producteur | Période | Licence |
|---|---|---|---|
| Audience de la télévision (onglet O&C) | CNC | 1998–2025 | Licence Ouverte |
| Classement thématique des sujets de journaux télévisés | INA | 2000–2020 | Licence Ouverte |
| Les Français et l'information – Baromètre | Arcom | vagues 2023 et 2025 | Licence Ouverte v2 |
| Financement de la télévision, VàD, télévision de rattrapage, films à la télévision, programmes audiovisuels | CNC | variable | Licence Ouverte |

Les fichiers bruts ne sont pas versionnés : le script les télécharge et tient un registre (licence, dates,
taille, empreinte SHA-256) dans [`data/metadata/sources.csv`](data/metadata/sources.csv).

## Reproduire

```bash
pip install -r requirements-dev.txt
python scripts/telecharger_donnees.py   # sources brutes + registre
python -m pipeline.run_q1_q3            # offre et consommation (CNC, INA)
python -m pipeline.run_q2               # contenu des JT (INA)
python -m pipeline.run_q4               # usages déclarés (Arcom)
pytest                                  # contrôles de qualité et contre-vérifications
python scripts/construire_site.py        # rapport + tableau de bord + accueil dans _site/
```

Le site est publié depuis la branche `gh-pages`, qui ne contient que le contenu de `_site/`.

## Méthode en bref

- **Ruptures de périmètre** : les séries CNC sont découpées en deux régimes (1998–2010, 2011–2025) ; on ne
  compare jamais une année d'un régime à une année de l'autre.
- **Volumes plutôt que parts** quand le total de référence change (minutes de sujets INA).
- **Sondage Arcom** : deux bases de formats différents harmonisées ; proportions pondérées ; intervalles de
  confiance sur l'effectif efficace ; écarts entre vagues testés avec correction de Holm.
- **Contrôles** : tests automatiques (`python -m pytest`), dont une relecture indépendante des fichiers sources et la vérification que le
  recodage Arcom retrouve à 1 point près les 13 chiffres publiés par l'Arcom.
- **Limites** : chaînes d'information en continu hors périmètre CNC ; INA arrêtée en 2020 ; valeurs CNC
  arrondies à l'unité en 2018–2023 ; vagues Arcom de saisons différentes. Détails dans le rapport.

## Structure du dépôt

```
├── scripts/telecharger_donnees.py   téléchargement des sources + registre SHA-256
├── pipeline/                        chargement, indicateurs, figures, chiffres
│   ├── sources.py  arcom.py         lecture et harmonisation des sources
│   ├── indicateurs.py               tendances, rupture, rendement
│   ├── run_q1_q3.py run_q2.py run_q4.py
│   ├── figures.py chiffres.py       figures et chiffres partagés par les livrables
├── tests/                           contrôles de qualité et contre-vérifications
├── data/raw/                        sources brutes (non versionnées)
├── data/clean/                      tables produites (versionnées)
├── data/metadata/                   registre des sources, instantané des métadonnées data.gouv
├── rapport/  tableau-de-bord/  site/ livrables Quarto (site/ = page d'accueil)
├── style/                         thème commun et polices intégrées (SIL OFL)
├── docs/cadrage-v2.md               note de cadrage et décisions
└── archive/                         livrables de la v1, conservés pour l'historique
```

## Historique

La **v1** (avril 2026, tag `v1.0`), livrable du défi de l'Open Data University, concluait à une « Grande Inversion » : la part des JT dans l'offre aurait
été divisée par deux. La **v2**, menée ensuite à titre personnel, montre que ce constat venait surtout d'un changement de périmètre de mesure
en 2011, et élargit l'analyse au contenu des JT et aux usages déclarés. Le détail des corrections est dans
[`CHANGELOG.md`](CHANGELOG.md).

## Citer ce projet

> Privat, F. (2026). *Les JT ont-ils perdu leur place ? Données du CNC, de l'INA et de l'Arcom, de 1998 à 2025.* Projet personnel.
> https://github.com/DJ-Papy/place-des-jt

Données : CNC, INA, Arcom, via data.gouv.fr. Outils : Python (pandas, DuckDB, SciPy, Plotly), Quarto, pytest.
Assistance : Claude (Anthropic).
