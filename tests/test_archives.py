"""Copies des documents de la v1 publiées sur le site : seule la marque de l'État est retirée."""

import sys
from pathlib import Path

from docx import Document
from pptx import Presentation

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))
import construire_site as S  # noqa: E402


def _textes_docx(chemin):
    return [p.text for p in Document(chemin).paragraphs]


def _textes_pptx(chemin):
    return [p.text for d in Presentation(chemin).slides for f in d.shapes if f.has_text_frame
            for p in f.text_frame.paragraphs]


def test_copies_sans_marque_etat(tmp_path):
    S.copier_archives(tmp_path)
    for lire, nom, dossier in [(_textes_docx, "ODU_S4_Rapport.docx", "docs"),
                               (_textes_pptx, "ODU_S4_Presentation.pptx", "docs")]:
        original = lire(S.ARCHIVES_V1 / dossier / nom)
        copie = lire(tmp_path / nom)
        assert S.MARQUE_ETAT in original
        assert S.MARQUE_ETAT not in copie
        assert [t for t in original if t.strip() != S.MARQUE_ETAT] == copie  # rien d'autre ne change
    assert (tmp_path / "datapackage.json").read_bytes() == (S.ARCHIVES_V1 / "datapackage.json").read_bytes()


def test_liens_de_la_page_archives():
    s = (RACINE / "site" / "archives.qmd").read_text(encoding="utf-8")
    for fichier in ["archives/v1/ODU_S4_Rapport.docx", "archives/v1/ODU_S4_Presentation.pptx",
                    "archives/v1/datapackage.json", "guide-v1.html"]:
        assert f"]({fichier})" in s
    assert "guide-v1.qmd" in str(S.PAGES) and "archives.qmd" in str(S.PAGES)
