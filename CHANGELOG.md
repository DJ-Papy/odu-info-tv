# Journal des versions

## v2 (en cours, branche `v2`) — projet personnel

Refonte de la méthode après relecture critique de la v1. Travail personnel, mené après le défi de
l'Open Data University et en dehors de son cadre.

### Corrections de fond
- **Rupture de périmètre de 2011.** La part des JT dans l'offre passe de 5,2 % (2010) à 2,3 % (2011)
  parce que la mesure s'élargit des 6 chaînes historiques aux chaînes de la TNT. À périmètre comparable,
  la baisse est faible (−0,5 pt sur 1998–2010, −0,1 pt sur 2011–2024). Le titre « la part des JT divisée
  par deux » de la v1 surestimait donc fortement le phénomène.
- **Ratio consommation / offre.** Il valait ×2,6 en 2010 et ×4,8 en 2011 : le « ×5,3 » de la v1 est propre
  au périmètre post-2011. Il mesure surtout l'horaire de diffusion (les JT passent aux heures de forte
  audience) et non une « demande non satisfaite ».
- **Valeurs 2018–2023 : vérifiées, conformes à la source.** Les séries O&C de la v1 sont identiques au
  fichier CNC mis à jour le 12/05/2026 (0 écart sur 1998–2024). Leur aspect « entier » vient du CNC, qui
  publie ces années arrondies à l'unité : une variation de quelques dixièmes de point n'y est pas
  interprétable. Une première alerte (27/11/2026) les supposait approximées : elle était erronée et a été
  corrigée.
- **Données 2025 disponibles.** Le fichier CNC de mai 2026 ajoute 2025 (JT : 2,05 % de l'offre,
  11,83 % de la consommation).
- **Prototype à données fictives** (`dashboard-dsfr-v3.jsx`) archivé dans `archive/`.

### Résultats Q1 (offre) et Q3 (consommation) — `python -m pipeline.run_q1_q3`
- **Offre :** à périmètre comparable, la part des JT ne recule pas de façon nette (1998–2010 : 5,7 → 5,2 %,
  pente −0,01 pt/an, IC à 95 % [−0,06 ; +0,03] ; 2011–2025 : 2,3 → 2,05 %, pente −0,01 pt/an,
  IC [−0,03 ; +0,02]). Le saut 2010 → 2011 (−2,9 pts) vient du changement de périmètre.
- **Volume absolu (INA) :** les sujets des JT du soir des 5 chaînes historiques représentent 117 min par jour
  en 2017–2019 contre 112 en 2000–2002 (+0,6 min/an, IC [+0,1 ; +1,1]), avec moins de sujets mais plus
  longs (1,46 → 1,67 min). La hausse vient surtout de M6.
- **Consommation :** 14,4 → 13,4 % sur 1998–2010 (pente non significative) ; baisse sur 2011–2017
  (11,1 → 9,5 %), puis niveau plus élevé depuis 2018 (12,2 % en moyenne), qui coïncide avec un changement
  de mesure Médiamétrie (autres écrans) et la crise sanitaire.
- **Rendement d'audience :** les JT sont le genre au plus fort rendement chaque année de 1998 à 2025, mais le
  changement de périmètre multiplie leur rendement par 1,87 en 2011 : on ne compare qu'à l'intérieur d'un régime.
- **Indicateur écarté :** les minutes de JT regardées par jour (part × durée d'écoute), car la durée d'écoute
  change de définition en 2011, 2014, 2016, 2018 et 2024.

### Résultats Q4 (ce que les Français déclarent) — `python -m pipeline.run_q4`
Baromètre Arcom, vagues nov.–déc. 2023 (n = 3 346) et juin–juil. 2025 (n = 3 377), pondérées, IC à 95 %
sur l'effectif efficace de Kish. L'harmonisation retrouve les 13 chiffres publiés par l'Arcom à ±1 pt.
- **La télévision reste le premier mode d'information** : 66 % s'informent par elle chaque jour en 2023,
  63 % en 2025 (écart non significatif) ; c'est aussi le mode préféré le plus cité (39 %, stable).
- **Fracture d'âge nette** (2025, chaque jour) : télévision 43 % chez les 15–24 ans contre 78 % chez les
  65 ans et plus ; réseaux sociaux 66–70 % chez les 15–24 ans contre 20 %.
- **Mode préféré des 15–24 ans** : réseaux sociaux, plateformes ou IA pour 54 % en 2025 (45 % en 2023,
  écart non significatif à 5 %) ; TV, radio ou presse pour 26 %.
- **JT** (base : intéressés par l'information générale, 87–88 %) : 75 % regardent régulièrement au moins un
  JT national en 2025 (78 % en 2023) ; 68 % chez les 15–24 ans, stable.
- **Comparabilité limitée entre vagues** : terrain d'hiver contre terrain d'été, institut et variables de
  redressement différents, question « mode principal » devenue « mode préféré », ajout de l'IA. Les baisses
  significatives (radio −6 pts, moteurs −5 pts, médias en ligne −9 pts) ne peuvent pas être attribuées à un
  changement de comportement.

### Résultats Q2 (contenu des JT du soir, INA 2000–2020) — `python -m pipeline.run_q2`
- **Pas d'uniformisation des JT.** La distance thématique moyenne entre les 5 JT (Jensen-Shannon, sur le
  temps d'antenne) augmente légèrement : 0,19–0,21 en 2000–2002, 0,23–0,27 en 2017–2019
  (+0,0026 par an, IC [+0,0017 ; +0,0035]). La hausse vient surtout d'Arte ; entre les quatre JT
  généralistes, elle est faible (+0,0011 par an, IC [0,0000 ; +0,0022]). Même résultat en nombre de sujets.
- **Les JT les plus proches** : France 2 et France 3 (0,08), France 2 et TF1 (0,09). Arte se distingue de
  tous les autres (0,38 à 0,42).
- **Faits divers.** TF1 et France 2 ont des niveaux et des trajectoires très proches : hausse de 2000
  (2–2,5 % du temps d'antenne) à 2011–2013 (5–5,5 %), creux en 2016–2017 (2–2,6 %), remontée en 2019.
  Pas de tendance continue sur 2000–2019. M6 en diffuse le plus (jusqu'à 9,5 % en 2011). Nombre de sujets
  de faits divers : +68 % entre 2003 et 2012, du même ordre que le « +73 % en dix ans » publié en 2013.
- **Pics d'actualité** (mois où un thème dépasse sa médiane de plus de 4 écarts robustes) : santé en 2020
  (jusqu'à 76 % du temps d'antenne en avril), international en mars–avril 2003 et septembre 2001,
  politique au printemps 2017, janvier et novembre 2015, sport en juin–juillet 2006, hommages en 2004,
  2009, 2017 et 2019. Les attentats de 2015 sont classés par l'INA en « Politique France ».

### Livrables v2
- `rapport/rapport.qmd` → `rapport.html` : rapport court (problématique, données, méthode, résultats Q1–Q4,
  limites, recommandations, reproductibilité).
- `tableau-de-bord/index.qmd` → `index.html` : tableau de bord statique en 5 pages.
- Tous les chiffres cités sont lus dans `data/clean/` (`pipeline/chiffres.py`) ; figures communes dans
  `pipeline/figures.py`.
- Livrables de la v1 (dashboard Dash, guide, rapport Word, présentation) déplacés dans `archive/v1/`.
- README réécrit pour la v2.
- Titre : « Les JT ont-ils perdu leur place ? », sous-titre « Données du CNC, de l'INA et de l'Arcom, de
  1998 à 2025 » (remplace le titre provisoire de la v2).
- Mise en forme commune aux trois pages (`style/theme.scss`, `style/tableau.scss`). Continuité avec la v1 :
  ses couleurs (bleu #000091, rouge #E1000F, gris de surface). Différence : ni police Marianne ni
  composants du DSFR (réservés aux services de l'État), bandeau-titre façon synthé de JT, polices Archivo
  et Source Serif 4 intégrées aux fichiers (licence SIL OFL). Corrige un bug d'affichage : avec le thème Cosmo, l'import de police Google
  privé de son point-virgule annulait toutes les variables du thème (texte en Times New Roman, noir).
- Graphique de rendement : une étiquette par genre (celle des JT était masquée) ; note du graphique par âge
  placée en pixels sous l'axe.
- Page « Archives de la v1 » sur le site (`site/archives.qmd`) : ce qu'était la v1, pourquoi elle a été
  refaite, comparaison v1/v2, rapport et présentation à télécharger, guide méthodologique en page web
  (`site/guide-v1.qmd`). Les copies publiées n'ont qu'une modification : la mention « RÉPUBLIQUE
  FRANÇAISE », réservée aux services de l'État, est retirée de leur page de titre.
- Nombres de tests retirés des textes (ils devenaient faux à chaque ajout de test).
- Encart « Comment lire ce graphique » sous chacun des 9 graphiques (rapport, tableau de bord, accueil),
  avec un exemple de lecture dont les chiffres sont calculés depuis `data/clean/` (`pipeline/lecture.py`,
  `tests/test_lecture.py`). Le tableau de bord défile désormais pour laisser la place aux encarts.
- Graphiques : une étiquette par thème dans la carte de chaleur (une sur deux était masquée), annotation de
  rupture du CNC déplacée (elle chevauchait la légende).
- Dépôt renommé `odu-info-tv` → `place-des-jt` (30/11/2026) : la v2 est un projet personnel, hors ODU. Site :
  https://dj-papy.github.io/place-des-jt/
- Pages HTML construites retirées du suivi Git (14 Mo par reconstruction) : elles sont publiées sur la
  branche `gh-pages`.
- Publication séparée de la v2 sur GitHub Pages (`site/index.qmd`, `scripts/construire_site.py`, branche
  `gh-pages`), distincte des publications de la v1 (Hugging Face, data.gouv.fr).

### Nouveautés
- Script reproductible de téléchargement des sources avec registre et empreintes SHA-256
  (`scripts/telecharger_donnees.py`, testé hors ligne dans `tests/`) : réessais en cas de coupure réseau,
  détection du format réel (le fichier « Films à la télévision » est déclaré .xls mais servi en .xlsx),
  instantané des métadonnées data.gouv utilisées (`data/metadata/datagouv_snapshot.json`).
- `pipeline/` : chargement des sources en tables propres (repérage des tableaux par leur titre, régimes de
  périmètre, signalement des valeurs arrondies), indicateurs et tables `data/clean/*.csv`.
- `tests/test_pipeline.py` : contrôles de qualité (années, genres, totaux à 100 %) et contre-vérification
  indépendante (relecture openpyxl du fichier CNC, recalcul pandas des volumes INA).
- `pipeline/arcom.py` et `pipeline/run_q4.py` : harmonisation des deux bases Arcom (formats différents),
  proportions pondérées, intervalles de Wilson sur effectif efficace, écarts entre vagues avec correction de
  Holm ; `tests/test_arcom.py` valide le recodage contre les chiffres publiés.
- `pipeline/run_q2.py` et `tests/test_q2.py` : répartitions thématiques, distance de Jensen-Shannon
  (contre-calculée à la main dans les tests), faits divers, pics mensuels par écart robuste (MAD).
- Ajout du baromètre Arcom *Les Français et l'information* (vagues 2023 et 2025) : ce que les Français
  déclarent de leur rapport à l'information.

## v1.0 (07/04/2026) — livrable Open Data University, saison 4

Version publiée en réutilisation sur data.gouv.fr dans le cadre du défi :
« Les Français et l'info TV : le paradoxe des journaux télévisés (2000–2024) ».
