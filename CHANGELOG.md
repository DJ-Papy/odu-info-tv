# Journal des versions

## v2 (en cours, branche `v2`)

Refonte de la méthode après relecture critique de la v1.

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

### Nouveautés
- Script reproductible de téléchargement des sources avec registre et empreintes SHA-256
  (`scripts/telecharger_donnees.py`, testé hors ligne dans `tests/`) : réessais en cas de coupure réseau,
  détection du format réel (le fichier « Films à la télévision » est déclaré .xls mais servi en .xlsx),
  instantané des métadonnées data.gouv utilisées (`data/metadata/datagouv_snapshot.json`).
- Ajout du baromètre Arcom *Les Français et l'information* (vagues 2023 et 2025) : ce que les Français
  déclarent de leur rapport à l'information.

## v1.0 (07/04/2026)

Version publiée en réutilisation sur data.gouv.fr :
« Les Français et l'info TV : le paradoxe des journaux télévisés (2000–2024) ».
