# Archive

Fichiers conservés pour l'historique du projet. **Ils ne doivent pas être réutilisés.**

| Fichier | Pourquoi il est archivé |
|---|---|
| `dashboard-dsfr-v3-donnees-illustratives.jsx` | Prototype de dashboard React alimenté par des données **illustratives** (fictives), et non par les sources INA / CNC. Plusieurs valeurs sont incompatibles avec les sources : consommation des JT croissante (9,1 → 12,8 %) alors qu'elle baisse dans les données CNC (14,4 → 11,6 %), part de la politique à 28 % des sujets en 2000 (6,8 % pour « Politique France » dans les données INA), redevance en hausse jusqu'en 2024 alors qu'elle a été supprimée en 2022. Ce fichier n'a pas alimenté la page publiée sur Hugging Face. |
| `v1/dashboard-dash/` | Dashboard Dash de la v1 (« La Grande Inversion »). Ses séries sont conformes au fichier CNC, mais il présente comme un recul de l'offre ce qui est surtout un changement de périmètre (2011). Remplacé par `tableau-de-bord/`. |
| `v1/datapackage.json` | Métadonnées des tables de la v1, qui n'existent plus dans `data/clean/`. Le registre des sources est désormais `data/metadata/sources.csv`. |
| `v1/docs/` | Guide méthodologique, rapport Word et présentation de la v1, même limite. Remplacés par `rapport/`. |
