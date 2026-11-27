# ODU v2 — Note de cadrage (redémarrage, 27/11/2026)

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
- Objectif : v2 de la réutilisation publiée + projet portfolio.
- Le titre « Grande Inversion » est abandonné si le recalcul le contredit.
- Périmètre : Q1 à Q4 (axe déclaratif Arcom inclus) ; Q5 femmes non retenue.
- Livrables réduits : jeux de données nettoyés + 1 dashboard + rapport court.
- Repo v1 accessible localement (copie dans Téléchargements\odu-info-tv).

## 6. Constats sur le repo v1 (27/11/2026)
- data/raw et data/clean sont vides : le projet n'est pas reproductible depuis le repo.
- dashboard/app.py embarque des séries « démo » O&C 1998–2024. Pré-test sur ces séries :
  - JT 1998→2010 : offre −0,5 pt, conso −1,0 pt, RS 2,53 → 2,58 (stable).
  - JT 2011→2024 : offre −0,1 pt, conso +0,5 pt, RS 4,83 → 5,27.
  - Saut 2010→2011 : offre −2,9 pts, conso −2,3 pts, RS 2,58 → 4,83. Le « ×5,3 » est donc un chiffre propre au périmètre post-2011.
  - RS 2024 d'autres genres : jeux 2,55, sport 4,25, films 1,45. Un RS > 1 n'est pas spécifique aux JT (effet d'horaire probable).
  - Alerte : 64 valeurs sur 72 de 2018–2023 sont des entiers ronds, contre 13 sur 120 en 1998–2017. Ces valeurs ont probablement été approximées et doivent être vérifiées sur le fichier source avant tout usage.
- Licences vérifiées sur data.gouv : CNC Audience TV et INA sous Licence Ouverte (fr-lo), Arcom sous Licence Ouverte v2. La republication de données dérivées avec attribution est possible.
- Repo GitHub DJ-Papy/odu-info-tv : un seul commit (89fbd0e, 07/04/2026, branche master), pas de données. C'est la version de référence ; la copie locale dans Téléchargements correspond à un état antérieur (branche main, dashboard-responsive.jsx).
- `dashboard/dashboard-dsfr-v3.jsx` (GitHub) repose sur des données explicitement « illustratives — remplacer par données réelles » : consommation JT croissante 9,1 → 12,8 %, Politique à 28 % des sujets en 2000, chaînes info dans une heatmap INA, redevance en hausse jusqu'en 2024. À retirer ou à archiver avec un avertissement.
- Page Hugging Face publiée (réutilisation data.gouv) : elle utilise les mêmes séries que app.py, y compris les valeurs 2018–2023 suspectes.
- README : producteurs mal attribués (Médiamétrie/IREP au lieu de CNC), lien data.gouv INA erroné, `TON-USERNAME`, artefact d'encodage en fin de fichier ; le guide utilise un IPC « approximatif ».

## 7. Feuille de route v2
- Livrables : Quarto (rapport + dashboard statique) alimenté par un pipeline DuckDB unique.
- Phase 1, ingestion : fichiers bruts, manifeste (URL, date, licence, empreinte SHA-256), tests de schéma.
- Phase 2, Q1 et Q3 : recalcul à périmètre constant, volumes absolus INA.
- Phase 3, Q2 : distance thématique entre chaînes, faits divers, pics d'actualité.
- Phase 4, Q4 : baromètre Arcom 2023 et 2025, pondéré, IC à 95 %, comparabilité des questions.
- Phase 5 : synthèse, titre final, publication (v2 de la réutilisation + jeux de données), tag v1 / v2 et CHANGELOG.
