"""Télécharge les données sources du projet depuis data.gouv.fr et tient un registre.

Usage :
    python scripts/telecharger_donnees.py            # télécharge ce qui manque
    python scripts/telecharger_donnees.py --force    # retélécharge tout

Les URL des fichiers sont lues à chaque exécution dans l'API data.gouv.fr :
si un producteur publie une nouvelle version, c'est elle qui est récupérée,
et le registre garde la trace de ce qui a été utilisé.

Sorties :
    data/raw/<source>/<fichier>   fichiers bruts, jamais modifiés à la main
    data/metadata/sources.csv     registre : jeu, ressource, licence, date de
                                  mise à jour, date de téléchargement,
                                  taille, empreinte SHA-256, chemin local

Seule la bibliothèque standard est utilisée.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import unicodedata
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://www.data.gouv.fr/api/1/datasets/{slug}/"
RACINE = Path(__file__).resolve().parents[1]
DOSSIER_RAW = RACINE / "data" / "raw"
REGISTRE = RACINE / "data" / "metadata" / "sources.csv"

# (dossier local, slug data.gouv, formats exclus)
SOURCES = [
    ("ina", "classement-thematique-des-sujets-de-journaux-televises-janvier-2000-decembre-2020", set()),
    ("cnc", "audience-de-la-television", set()),
    ("cnc", "financement-de-la-television", set()),
    ("cnc", "consommation-des-menages-en-video-a-la-demande", set()),
    ("cnc", "television-de-rattrapage-ou-a-la-demande-offre-consommation-et-usage", set()),
    ("cnc", "films-a-la-television", set()),
    ("cnc", "classement-des-films-les-plus-diffuses-sur-les-chaines-nationales-gratuites-depuis-1957-1", set()),
    ("cnc", "programmes-audiovisuels-offre-consommation-cout-de-grille-investissements", set()),
    # La base 2024 existe en .txt et en .xlsx : on garde le .xlsx.
    ("arcom", "les-francais-et-linformation-barometre", {"txt"}),
]

COLONNES = [
    "source", "jeu_slug", "jeu_titre", "producteur", "licence", "ressource_titre",
    "format", "url", "maj_producteur", "telecharge_le", "octets", "sha256", "chemin",
]

USER_AGENT = "odu-info-tv/2.0 (+https://github.com/DJ-Papy/odu-info-tv)"


def nom_fichier(titre: str, fmt: str) -> str:
    """Nom de fichier ASCII stable à partir du titre de la ressource."""
    base = unicodedata.normalize("NFKD", titre).encode("ascii", "ignore").decode()
    base = re.sub(r"[^A-Za-z0-9]+", "_", base).strip("_").lower()[:120] or "ressource"
    fmt = (fmt or "bin").lower().strip(".")
    return base if base.endswith("_" + fmt) else f"{base}.{fmt}"


def lire_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def telecharger(url: str, cible: Path) -> tuple[int, str]:
    """Télécharge vers un fichier temporaire, puis renomme. Renvoie (octets, sha256)."""
    url = re.sub(r"^http://", "https://", url)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    cible.parent.mkdir(parents=True, exist_ok=True)
    tmp = cible.with_suffix(cible.suffix + ".part")
    h, n = hashlib.sha256(), 0
    with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
        while bloc := r.read(1 << 20):
            f.write(bloc)
            h.update(bloc)
            n += len(bloc)
    if n == 0:
        tmp.unlink()
        raise RuntimeError(f"fichier vide : {url}")
    tmp.replace(cible)
    return n, h.hexdigest()


def sha256_fichier(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        while bloc := f.read(1 << 20):
            h.update(bloc)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--force", action="store_true", help="retélécharger les fichiers déjà présents")
    args = p.parse_args(argv)

    lignes, erreurs = [], 0
    maintenant = datetime.now(timezone.utc).isoformat(timespec="seconds")

    for dossier, slug, exclus in SOURCES:
        try:
            jeu = lire_json(API.format(slug=slug))
        except Exception as e:  # noqa: BLE001 — on veut continuer sur les autres jeux
            print(f"ERREUR API {slug} : {e}", file=sys.stderr)
            erreurs += 1
            continue
        producteur = (jeu.get("organization") or {}).get("name", "")
        for res in jeu.get("resources", []):
            fmt = (res.get("format") or "").lower()
            if fmt in exclus:
                continue
            cible = DOSSIER_RAW / dossier / nom_fichier(f"{slug[:60]}_{res['title']}", fmt)
            try:
                if cible.exists() and not args.force:
                    octets, sha = cible.stat().st_size, sha256_fichier(cible)
                    etat = "déjà présent"
                else:
                    octets, sha = telecharger(res["url"], cible)
                    etat = "téléchargé"
            except Exception as e:  # noqa: BLE001
                print(f"ERREUR {res['title']} : {e}", file=sys.stderr)
                erreurs += 1
                continue
            print(f"{etat:>13} | {octets / 1e6:7.2f} Mo | {cible.relative_to(RACINE).as_posix()}")
            lignes.append({
                "source": dossier, "jeu_slug": slug, "jeu_titre": jeu.get("title", ""),
                "producteur": producteur, "licence": jeu.get("license", ""),
                "ressource_titre": res.get("title", ""), "format": fmt, "url": res.get("url", ""),
                "maj_producteur": res.get("last_modified", ""), "telecharge_le": maintenant,
                "octets": octets, "sha256": sha, "chemin": cible.relative_to(RACINE).as_posix(),
            })

    REGISTRE.parent.mkdir(parents=True, exist_ok=True)
    with open(REGISTRE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES)
        w.writeheader()
        w.writerows(lignes)
    print(f"\n{len(lignes)} fichiers dans le registre {REGISTRE.relative_to(RACINE).as_posix()}"
          f" — {erreurs} erreur(s)")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
