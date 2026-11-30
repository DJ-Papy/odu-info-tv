# Information TV v2 — Note de cadrage (redémarrage, 27/11/2026)

La v1 était le livrable du défi Open Data University (saison 4). La v2 est un projet personnel (portfolio), mené en dehors du cadre de l'ODU.

## 1. Bilan v1 (janv. → juil. 2026)
- Défi : ODU saison 4 « Les Françaises et Français face à l'information » (3 axes : thèmes TV/radio, représentation des femmes, rapport des Français à l'information).
- Problématique retenue : « La Grande Inversion » : part des JT dans l'offre 5,7 % → 2,2 % (1998→2024) contre une consommation de 14,4 % → 11,6 %.
- Indicateurs : EOD = conso % − offre % ; RS = conso / offre (×5,3 pour les JT en 2024).
- Sources : INA thèmes JT 2000–2020 ; CNC Audience TV (O&C, PartdAudience, DuréeEcoute1, TopAudiences) ; CNC Financement TV ; VàD, replay, films TV, programmes audiovisuels.
- Livrables : dashboards Dash et React/DSFR, index.html sur HF Spaces, rapport Word, 3 decks, guide méthodo, repo DJ-Papy/odu-info-tv, réutilisation data.gouv du 07/04/2026.

## 2. Critique de la méthodologie v1
1. Chiffre-titre en grande partie artefactuel : la part des JT dans l'offre fait −0,5 pt sur 1998–2010 et −0,1 pt sur 2011–2024 ; −2,9 pts viennent du changement de périmètre de 2011 (effet de dénominateur). Conso à recalculer de la même façon.
2. RS et EOD mesurent l'emplacement dans la grille (JT aux heures de forte audience, offre comptée sur 24 h), pas une « demande non satisfaite ». À reformuler en « rendement d'audience par heure diffusée ».
3. « Demande » = comportement d'audience TV uniquement ; le baromètre Arcom (déclaratif, microdonnées), qui fait partie de la liste du défi, n'a pas été utilisé.
4. Axes du défi non couverts : représentation des femmes, radio.
5. Causalités suggérées par juxtaposition de séries annuelles (~21 points), sans protocole.
6. INA sous-exploité (proximité éditoriale entre chaînes, faits divers, événements) ; il ne couvre que les JT du soir de 5 chaînes.
7. Message : période « 2000–2024 » alors que l'INA s'arrête en 2020 ; brouillon de hook « jamais autant regardé le JT » contredit par les données.
8. Process : livrables dispersés, effort important sur le style ; l'usage du DSFR est réservé à l'État (à vérifier) ; données CNC retirées du repo « pour licence » alors qu'elles sont sous Licence Ouverte (vérifié, cf. §6).

## 3. Méthodologie v2 proposée
- Questions testables avant les données, chacune avec hypothèse, indicateur, source et contre-test.
- Q1 Offre à périmètre constant (sous-périodes CNC + volumes absolus INA, insensibles au dénominateur).
- Q2 Contenu : distributions thématiques par chaîne, distance de Jensen-Shannon, faits divers TF1 / France 2, détection d'événements.
- Q3 Consommation : RS reformulé, par sous-période ; info continue.
- Q4 Rapport déclaré : Arcom 2023 et 2025, pondération POIDS03, IC à 95 %, comparabilité des questions entre vagues.
- Q5 (option) : temps de parole femmes/hommes.
- Règles : couper aux ruptures ; volumes avant parts ; pas de causalité sans protocole ; marges d'erreur.
- Pipeline : raw → clean → indicateurs testés (DuckDB + notebooks/Quarto) ; 1 dashboard ; datapackage Frictionless ; le repo comme source de vérité unique.

## 4. Inventaire des données (vérifié le 27/11/2026 via l'API data.gouv)
### Jeux v1 (à conserver)
| Jeu | Producteur | Dernière MAJ | Remarque |
|---|---|---|---|
| Classement thématique des sujets de JT (2000–2020) | INA | 15/10/2024 | Même CSV que v1 |
| Audience de la télévision | CNC | 13/05/2026 | MAJ après la v1 → 2025 probablement ajouté (à vérifier) |
| Financement de la télévision | CNC | 10/06/2021 | Figé ; métadonnées 1998–2012 incohérentes avec l'onglet pub 2000–2020 |
| Consommation des ménages en VàD | CNC | 13/05/2026 | MAJ |
| Télévision de rattrapage | CNC | 05/07/2023 | Inchangé |
| Films à la télévision / Films les plus diffusés depuis 1957 | CNC | 13/05/2026 | MAJ |
| Programmes audiovisuels (offre, conso, coût de grille) | CNC | 24/07/2018 | Figé 1998–2011 |

### Liste du défi, non utilisés en v1
- Les Français et l'information – Baromètre (Arcom) : vague 1 du 22/11 au 20/12/2023 (n = 3 356), vague 2 du 16/06 au 23/07/2025 (n = 3 377) ; base anonymisée, datamap, POIDS03.
- Temps de parole H/F TV et radio 1995–2019 (INA, inaSpeechSegmenter, 21 radios, 34 TV).
- Temps de parole F/H des programmes déclarés au CSA 2019–2020 (INA ; par genre de programme et par chaîne).

### Hors liste
- Les Français et les fausses informations (Arcom, 2026, n = 2 000, microdonnées).
- Tendances audio-vidéo – Baromètre (Arcom, bases 2025 et 2026).
- Baromètre du numérique 2007–2026 (Arcep/CGE/ANCT/Arcom, CSV).
- Temps de parole politique (Arcom, élections 2022, 2024, 2026) ; consolidation non officielle depuis 2016 (Tant de parole).
- data.ina.fr : thèmes JT sur le même périmètre 2000–2020 ; femmes-hommes par IA (5 radios, 8 TV, 5 chaînes info), sans export officiel ; extraction communautaire 2015–2025 (non officielle).

### Trou de données
- Pas de données ouvertes sur les thèmes des JT après 2020, ni sur les thèmes des chaînes d'info continue.

## 5. Décisions (27/11/2026)
- Objectif : v2 personnelle (portfolio), hors Open Data University. La v1 reste le livrable ODU (précisé par Florian le 28/11/2026).
- Le titre « Grande Inversion » est abandonné si le recalcul le contredit.
- Périmètre : Q1 à Q4 (axe déclaratif Arcom inclus) ; Q5 femmes non retenue.
- Livrables réduits : jeux de données nettoyés + 1 dashboard + rapport court.
- Repo v1 accessible localement (copie dans Téléchargements\odu-info-tv).

## 6. Constats sur le repo v1 (27/11/2026)
- data/raw et data/clean sont vides : le projet n'est pas reproductible depuis le repo.
- Vérification sur le fichier CNC « Audience de la télévision » (mis à jour le 12/05/2026, téléchargé le 27/11/2026) :
  - Les séries O&C de la v1 (app.py et page Hugging Face) sont identiques à la source : 0 écart sur 1998–2024.
  - Les valeurs 2018–2023 sont entières parce que le CNC les publie arrondies à l'unité (102 valeurs sur 120). L'alerte « valeurs approximées » du 27/11 était erronée et a été corrigée (page HF, README, CHANGELOG). Conséquence : sur 2018–2023, une variation de quelques dixièmes de point n'est pas interprétable.
  - JT 1998→2010 : offre 5,7 → 5,2 %, conso 14,4 → 13,4 %, RS 2,53 → 2,58 (stable).
  - Saut 2010→2011 : offre 5,2 → 2,3 %, conso 13,4 → 11,1 %, RS 2,58 → 4,83. Le « ×5,3 » est propre au périmètre post-2011.
  - 2011→2025 : offre 2,3 → 2,05 %, conso 11,1 → 11,83 %, RS 4,83 → 5,76.
  - RS 2025 par genre : JT 5,76 ; sport 4,52 ; jeux 2,51 ; films 1,91 ; fictions 1,02 ; magazines 0,73 ; jeunesse 0,21. Un RS > 1 n'est pas propre aux JT (effet d'horaire probable).
  - Le périmètre bouge aussi hors 2011 (note du fichier) : France 5 passe de 3h–19h à 24h/24 en 2010 ; chaînes TNT ajoutées ou retirées en 2013, 2014, 2016, 2021, 2025. Le « périmètre constant » après 2011 n'est qu'approché.
- Licences vérifiées sur data.gouv : CNC Audience TV et INA sous Licence Ouverte (fr-lo), Arcom sous Licence Ouverte v2. La republication de données dérivées avec attribution est possible.
- Repo GitHub DJ-Papy/odu-info-tv : un seul commit (89fbd0e, 07/04/2026, branche master), pas de données. C'est la version de référence ; la copie locale dans Téléchargements correspond à un état antérieur (branche main, dashboard-responsive.jsx).
- `dashboard/dashboard-dsfr-v3.jsx` (GitHub) repose sur des données explicitement « illustratives — remplacer par données réelles » : consommation JT croissante 9,1 → 12,8 %, Politique à 28 % des sujets en 2000, chaînes info dans une heatmap INA, redevance en hausse jusqu'en 2024. À retirer ou à archiver avec un avertissement.
- Page Hugging Face publiée (réutilisation data.gouv) : mêmes séries que app.py, conformes à la source. Avertissement de lecture ajouté le 27/11/2026 (rupture 2011, arrondis 2018–2023).
- README : producteurs mal attribués (Médiamétrie/IREP au lieu de CNC), lien data.gouv INA erroné, `TON-USERNAME`, artefact d'encodage en fin de fichier ; le guide utilise un IPC « approximatif ».

## 7. Feuille de route v2
- Livrables : Quarto (rapport + dashboard statique) alimenté par un pipeline DuckDB unique.
- Phase 1, ingestion : fait le 27/11/2026, 15 fichiers téléchargés par scripts/telecharger_donnees.py, registre data/metadata/sources.csv. Reste : tests de schéma.
- Phase 2, Q1 et Q3 : fait le 27/11/2026 (pipeline/run_q1_q3.py, tables data/clean/, 13 tests).
  - Offre : pas de recul net à périmètre comparable (R1 5,7 → 5,2 %, pente −0,01 pt/an, IC [−0,06 ; +0,03] ; R2 2,3 → 2,05 %, IC [−0,03 ; +0,02]). Le −2,9 pts de 2011 vient du périmètre.
  - INA : 112 → 117 min/jour de sujets (moyennes 2000–02 et 2017–19, 5 JT du soir), +0,6 min/an (IC [+0,1 ; +1,1]) ; sujets −9 % mais plus longs (1,46 → 1,67 min). Hausse portée par M6 (+9,5 min), TF1 −2,5, Arte −2,0.
  - Consommation : R1 14,4 → 13,4 % (non significatif) ; R2 baisse 2011–2017 (11,1 → 9,5 %, −0,27 pt/an), puis 12,2 % en moyenne sur 2018–2025 (coïncide avec la mesure « autres écrans » de 2018 et la crise sanitaire ; non attribuable).
  - Rendement : les JT sont 1ers chaque année 1998–2025, mais la rupture multiplie leur rendement par 1,87 (jeux ×1,66, fictions ×0,75) : comparaisons à l'intérieur d'un régime uniquement.
  - Indicateur écarté : minutes de JT regardées par jour (durée d'écoute redéfinie en 2011, 2014, 2016, 2018, 2024).
  - Les chaînes d'info continue sont hors du périmètre O&C (liste du CNC) : la « consommation d'information » TV y est donc sous-estimée.
- Phase 3, Q2 : fait le 28/11/2026 (pipeline/run_q2.py, tables data/clean/q2_*, tests/test_q2.py).
  - Pas d'uniformisation : distance de Jensen-Shannon moyenne 0,19–0,21 (2000–02) → 0,23–0,27 (2017–19), +0,0026/an (IC [0,0017 ; 0,0035]) ; surtout Arte ; entre généralistes +0,0011/an (IC [0 ; 0,0022]).
  - Paires les plus proches : France 2–France 3 (0,08), France 2–TF1 (0,09) ; Arte à part (0,38–0,42).
  - Faits divers : TF1 ≈ France 2 ; hausse 2000 → 2011–13 (2–2,5 % → 5–5,5 %), creux 2016–17, remontée 2019 ; pas de tendance continue ; M6 au plus haut (9,5 % en 2011). Sujets +68 % 2003→2012 (cohérent avec le +73 % publié en 2013).
  - Pics : santé 2020 (76 % en avril), international mars–avril 2003 et sept. 2001, politique printemps 2017 et janv./nov. 2015 (attentats classés « Politique France » par l'INA), sport juin–juil. 2006, hommages 2004, 2009, 2017, 2019.
- Phase 4, Q4 : fait le 28/11/2026 (pipeline/arcom.py, run_q4.py, tables data/clean/q4_*, 16 tests de validation contre les chiffres publiés par l'Arcom, tous retrouvés à ±1 pt).
  - TV = 1er mode quotidien (66 % → 63 %, non significatif) et 1er mode préféré (39 %, stable). TV/radio/presse préférés par 61,5 % aux deux vagues.
  - Fracture d'âge 2025 (quotidien) : TV 43 % chez les 15–24 ans contre 78 % chez les 65+ ; réseaux sociaux 66–70 % contre 20 %. Croisement vers 35–49 ans.
  - Mode préféré 15–24 : réseaux/plateformes/IA 45 % → 54 % (non significatif à 5 %) ; 25–34 : 28 % → 39 % (significatif avant correction).
  - JT (base intéressés, 87–88 %) : au moins un JT national 78 % → 75 % ; 15–24 : 66 % → 68 % (stable).
  - Limites : saison du terrain (hiver contre été), institut, redressement (vote présidentiel en 2023 seulement), « mode principal » → « mode préféré », ajout de l'IA ; en 2023, modes en ligne non posés au téléphone (comptés comme non-usage, comme l'Arcom). Âges communs aux deux vagues : 15–24, 25–34, 35+ seulement.
  - Constat provisoire pour la problématique : les JT tiennent dans l'offre, l'audience et les déclarations ; la vraie fracture est générationnelle.
- Phase 5 : livrables faits le 28/11/2026 sur la branche v2 : rapport (rapport/rapport.qmd → HTML) et tableau de bord (tableau-de-bord/index.qmd → HTML, 5 pages), README réécrit, livrables v1 archivés (archive/v1/), 35 tests.
  - Titre retenu le 29/11/2026 : « Les JT ont-ils perdu leur place ? », sous-titre « Données du CNC, de l'INA et de l'Arcom, de 1998 à 2025 ». Charte : couleurs de la v1, sans Marianne ni DSFR.
  - Reste à faire : relecture par Florian ; tag v1.0 et fusion de v1-avertissements (côté Florian) ; fusion de v2 dans master ; la page Hugging Face et la réutilisation data.gouv restent le livrable ODU de la v1 (avertissement ajouté) ; publication séparée de la v2 : site en ligne depuis la branche gh-pages, dépôt renommé DJ-Papy/place-des-jt le 30/11/2026 (site : dj-papy.github.io/place-des-jt) ; fiche data.gouv.fr à faire par Florian (brouillon dans docs/publication-v2.md) ; publication éventuelle des tables data/clean/ en jeu de données.
