# Publication de la v2 — fiche de réutilisation data.gouv.fr (brouillon)

Brouillon à valider avant publication. La v2 est un projet personnel : elle se publie depuis le compte
personnel de l'auteur, pas sous l'organisation Open Data University. La réutilisation ODU de la v1 reste en
place comme trace du défi.

## Champs du formulaire

**Titre**
Les JT ont-ils perdu leur place ? Les journaux télévisés de 1998 à 2025

**Lien**
https://dj-papy.github.io/odu-info-tv/

**Type** : Visualisation (à vérifier dans la liste du formulaire)

**Thématique** : Culture, ou Société selon la liste proposée (à vérifier)

**Image** : `docs/couverture-v2.png` (page Synthèse du tableau de bord, 1280 × 720)

**Jeux de données associés** (les trois effectivement utilisés dans les résultats) :

- CNC — Audience de la télévision
  (`audience-de-la-television`)
- INA — Classement thématique des sujets de journaux télévisés (janvier 2000 - décembre 2020)
  (`classement-thematique-des-sujets-de-journaux-televises-janvier-2000-decembre-2020`)
- Arcom — Les Français et l'information - Baromètre
  (`les-francais-et-linformation-barometre`)

Les six autres jeux du CNC téléchargés (films, VàD, rattrapage, financement, programmes audiovisuels) ont
servi au contrôle du périmètre mais n'entrent dans aucun résultat : ne pas les associer.

**Mots-clés** : télévision, journal télévisé, information, médias, audience, jeunes, réseaux sociaux,
éducation aux médias

**Description**

> Projet personnel d'analyse de données ouvertes. Question : les journaux télévisés ont-ils perdu leur
> place en France ?
>
> Trois sources croisées :
> - CNC, Audience de la télévision (1998–2025) : part des JT dans l'offre et dans l'écoute ;
> - INA, classement thématique des sujets des JT du soir (2000–2020) : volume et thèmes ;
> - Arcom, baromètre « Les Français et l'information » (2023, 2025) : usages déclarés selon l'âge.
>
> Constats : à périmètre comparable, la place des JT dans l'offre est stable depuis 2010 ; ils restent le
> genre le plus regardé par heure diffusée ; leurs thèmes ne s'uniformisent pas. Ce qui change, c'est
> l'accès selon l'âge : en 2025, 43 % des 18–24 ans s'informent chaque jour par la télévision, contre 78 %
> des 65 ans et plus.
>
> Contenu : rapport (méthode, limites, recommandations), tableau de bord interactif, tables CSV et code
> Python reproductible, tests compris : https://github.com/DJ-Papy/odu-info-tv
>
> Cette version corrige une première analyse réalisée pour l'Open Data University (saison 4), dont le
> constat de « division par deux » venait d'un changement du périmètre de mesure du CNC en 2011.

## Ordre de publication

1. Activer GitHub Pages (Settings → Pages → Deploy from a branch → `gh-pages`, `/ (root)`).
2. Vérifier que https://dj-papy.github.io/odu-info-tv/ répond.
3. Décider du nom définitif du dépôt : un renommage change l'adresse du site et casserait le lien de la
   fiche (GitHub redirige les adresses du dépôt, pas celles de Pages).
4. Publier la fiche data.gouv.fr.
5. Facultatif : ajouter à la réutilisation ODU de la v1 une phrase renvoyant vers la v2, comme sur la page
   Hugging Face.
