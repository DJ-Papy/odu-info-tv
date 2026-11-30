"""Tests hors ligne du script de téléchargement (réseau simulé)."""

import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "telecharger_donnees.py"


@pytest.fixture
def module(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("telecharger_donnees", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "RACINE", tmp_path)
    monkeypatch.setattr(mod, "DOSSIER_RAW", tmp_path / "data" / "raw")
    monkeypatch.setattr(mod, "REGISTRE", tmp_path / "data" / "metadata" / "sources.csv")
    monkeypatch.setattr(mod, "SNAPSHOT", tmp_path / "data" / "metadata" / "datagouv_snapshot.json")
    monkeypatch.setattr(mod, "SOURCES", [
        ("cnc", "audience-de-la-television", set()),
        ("arcom", "barometre", {"txt"}),
    ])
    return mod


CONTENU = b"annee;offre\n2010;5.2\n"
JEUX = {
    "audience-de-la-television": {
        "title": "Audience de la télévision", "license": "fr-lo",
        "organization": {"name": "CNC"},
        "resources": [{"title": "Audience de la télévision", "format": "xlsx",
                       "url": "http://www.cnc.fr/get_file?uuid=1", "last_modified": "2026-05-13"}],
    },
    "barometre": {
        "title": "Baromètre", "license": "lov2", "organization": {"name": "Arcom"},
        "resources": [
            {"title": "Base 2024", "format": "xlsx", "url": "https://static.example/b.xlsx", "last_modified": "x"},
            {"title": "Base 2024", "format": "txt", "url": "https://static.example/b.txt", "last_modified": "x"},
        ],
    },
}


def faux_urlopen(appels):
    def _urlopen(req, timeout=None):
        url = req.full_url
        appels.append(url)
        for slug, jeu in JEUX.items():
            if url.endswith(f"/datasets/{slug}/"):
                return io.BytesIO(json.dumps(jeu).encode())
        return io.BytesIO(CONTENU)
    return _urlopen


def test_telecharge_filtre_et_enregistre(module, monkeypatch):
    appels = []
    monkeypatch.setattr(module.urllib.request, "urlopen", faux_urlopen(appels))
    assert module.main([]) == 0

    # http est forcé en https, le .txt exclu n'est jamais demandé
    assert "https://www.cnc.fr/get_file?uuid=1" in appels
    assert not any(u.endswith(".txt") for u in appels)

    lignes = list(csv.DictReader(open(module.REGISTRE, encoding="utf-8")))
    assert len(lignes) == 2
    attendu = hashlib.sha256(CONTENU).hexdigest()
    for ligne in lignes:
        assert ligne["sha256"] == attendu
        assert (module.RACINE / ligne["chemin"]).read_bytes() == CONTENU
    assert {l["licence"] for l in lignes} == {"fr-lo", "lov2"}


def test_ne_retelecharge_pas_sans_force(module, monkeypatch):
    appels = []
    monkeypatch.setattr(module.urllib.request, "urlopen", faux_urlopen(appels))
    module.main([])
    appels.clear()
    module.main([])
    assert all("/datasets/" in u for u in appels)  # seulement l'API, aucun fichier


def test_nom_fichier_ascii():
    spec = importlib.util.spec_from_file_location("t", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.nom_fichier("Audience de la télévision", "xlsx") == "audience_de_la_television.xlsx"
    assert mod.nom_fichier("Base anonymisée complète.csv", "csv") == "base_anonymisee_complete.csv"


def test_format_reel_corrige(module, monkeypatch):
    """Un fichier déclaré .xls mais servi en .xlsx est renommé, et n'est pas retéléchargé."""
    xlsx = b"PK\x03\x04" + b"0" * 20
    JEUX_XLS = {"audience-de-la-television": {**JEUX["audience-de-la-television"],
        "resources": [{**JEUX["audience-de-la-television"]["resources"][0], "format": "xls"}]}}
    monkeypatch.setattr(module, "SOURCES", [("cnc", "audience-de-la-television", set())])
    appels = []
    def _urlopen(req, timeout=None):
        appels.append(req.full_url)
        if "/datasets/" in req.full_url:
            return io.BytesIO(json.dumps(JEUX_XLS["audience-de-la-television"]).encode())
        return io.BytesIO(xlsx)
    monkeypatch.setattr(module.urllib.request, "urlopen", _urlopen)
    module.main([])
    ligne = next(csv.DictReader(open(module.REGISTRE, encoding="utf-8")))
    assert ligne["chemin"].endswith(".xlsx") and ligne["format_detecte"] == "xlsx"
    appels.clear()
    module.main([])
    assert all("/datasets/" in u for u in appels)


def test_instantane_sans_api(module, monkeypatch, tmp_path):
    appels = []
    monkeypatch.setattr(module.urllib.request, "urlopen", faux_urlopen(appels))
    snap = tmp_path / "snap.json"
    snap.write_text(json.dumps(JEUX), encoding="utf-8")
    assert module.main(["--metadonnees", str(snap)]) == 0
    assert not any("/datasets/" in u for u in appels)  # aucune requête à l'API
    assert set(json.loads(module.SNAPSHOT.read_text(encoding="utf-8"))) == set(JEUX)
