# Données sources (non versionnées)

Les fichiers bruts ne sont pas versionnés : ils se téléchargent depuis data.gouv.fr avec

```bash
python scripts/telecharger_donnees.py
```

Le script lit les URL dans l'API data.gouv.fr, range les fichiers dans `data/raw/<source>/`
et écrit le registre `data/metadata/sources.csv` (licence, date de mise à jour du producteur,
date de téléchargement, taille, empreinte SHA-256). Les fichiers de ce dossier ne sont jamais
modifiés à la main.

| Dossier | Jeux de données | Producteur | Licence |
|---|---|---|---|
| `ina/` | Classement thématique des sujets de journaux télévisés (2000–2020) | INA | Licence Ouverte |
| `cnc/` | Audience de la télévision ; Financement de la télévision ; Consommation des ménages en VàD ; Télévision de rattrapage ; Films à la télévision ; Films les plus diffusés depuis 1957 ; Programmes audiovisuels | CNC | Licence Ouverte |
| `arcom/` | Les Français et l'information – Baromètre (vagues 2023 et 2025) | Arcom | Licence Ouverte v2 |
