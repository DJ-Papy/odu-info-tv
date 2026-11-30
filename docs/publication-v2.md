# Publication de la v2

La v2 est un projet personnel : elle est publiée depuis le compte personnel de l'auteur, pas sous
l'organisation Open Data University. La réutilisation de la v1 reste en ligne comme trace du défi ODU.

| Où | Adresse | Date |
|---|---|---|
| Dépôt GitHub | https://github.com/DJ-Papy/place-des-jt (ex-`odu-info-tv`, renommé le 30/11/2026) | 30/11/2026 |
| Site (branche `gh-pages`) | https://dj-papy.github.io/place-des-jt/ | 29/11/2026 |
| Réutilisation data.gouv.fr de la v2 | https://www.data.gouv.fr/reuses/les-jt-ont-ils-perdu-leur-place-1998-2025 | 30/11/2026 |
| Réutilisation data.gouv.fr de la v1 (ODU) | https://www.data.gouv.fr/reuses/les-francais-et-linfo-tv-le-paradoxe-des-journaux-televises-2000-2024 | 07/04/2026 |

## Fiche data.gouv.fr de la v2 (telle que publiée)

- **Titre** : Les JT ont-ils perdu leur place ? (1998-2025)
- **Lien** : https://dj-papy.github.io/place-des-jt/
- **Type** : Visualisation
- **Thématique** : Culture et loisirs (comme la v1)
- **Image** : `docs/couverture-v2.png` (page Synthèse du tableau de bord, 1280 × 720)
- **Jeux de données associés** : les trois qui entrent dans les résultats.
  - CNC, Audience de la télévision (`audience-de-la-television`)
  - INA, Classement thématique des sujets de journaux télévisés (janvier 2000 - décembre 2020)
    (`classement-thematique-des-sujets-de-journaux-televises-janvier-2000-decembre-2020`)
  - Arcom, Les Français et l'information - Baromètre (`les-francais-et-linformation-barometre`)

  Les six autres jeux du CNC téléchargés (films, VàD, rattrapage, financement, programmes audiovisuels)
  ont servi au contrôle du périmètre mais n'entrent dans aucun résultat : ils ne sont pas associés.
- **Mots-clés** : journal-televise, jt, television, audience-television, information,
  medias-audiovisuels, cnc, ina, arcom, donnees-ouvertes
- **Description** :

> Projet personnel d'analyse de données ouvertes sur la place des journaux télévisés en France.
>
> Trois sources :
>
> - CNC, Audience de la télévision (1998-2025) : part des JT dans les programmes et dans l'écoute ;
> - INA, classement thématique des sujets des JT du soir (2000-2020) : durée et thèmes des sujets ;
> - Arcom, baromètre « Les Français et l'information » (2023 et 2025) : moyens d'information déclarés,
>   selon l'âge.
>
> À périmètre de mesure constant, la part des JT dans les programmes n'a pas baissé depuis 1998, et ils
> restent le genre le plus regardé par heure diffusée. Leurs thèmes ne se sont pas uniformisés. En 2025,
> 43 % des 18-24 ans s'informent chaque jour par la télévision, contre 78 % des 65 ans et plus.
>
> Le site contient un rapport (méthode, limites, recommandations), un tableau de bord et les tables
> produites en CSV. Le code Python est public et testé : https://github.com/DJ-Papy/place-des-jt
>
> Cette analyse corrige une première version réalisée pour l'Open Data University (saison 4) : la
> « division par deux » de la place des JT annoncée alors venait d'un changement du périmètre de mesure du
> CNC en 2011.

## Fiche data.gouv.fr de la v1

Phrase ajoutée le 30/11/2026 en tête de sa description, le reste étant inchangé :

> Mise à jour de novembre 2026 : le constat principal de cette version est à corriger. La « division par
> deux » de la part des JT vient d'un changement du périmètre de mesure du CNC en 2011 ; à périmètre
> constant, cette part a peu varié. L'analyse refaite est publiée ici :
> https://www.data.gouv.fr/reuses/les-jt-ont-ils-perdu-leur-place-1998-2025

## Si les chiffres changent

Les chiffres de la description de la fiche v2 sont saisis à la main sur data.gouv.fr : après une mise à
jour des données (par exemple l'ajout de l'année 2026 par le CNC), les vérifier dans `pipeline/chiffres.py`
et corriger la fiche.
