# -*- coding: utf-8 -*-
from pathlib import Path

import fitz


class ExtracteurPDF:
    """Extraction brute de texte depuis un PDF, page par page."""

    def extraire_texte_pages(self, chemin_pdf: str) -> list[str]:
        """
        Retourne une liste de textes, un élément par page.

        Args:
            chemin_pdf: Chemin du fichier PDF.

        Raises:
            FileNotFoundError: Si le fichier n'existe pas.
            ValueError: Si le chemin ne pointe pas vers un PDF.
        """
        chemin = Path(chemin_pdf)
        if not chemin.exists():
            raise FileNotFoundError(f"Fichier introuvable: {chemin_pdf}")
        if chemin.suffix.lower() != ".pdf":
            raise ValueError(f"Le fichier n'est pas un PDF: {chemin_pdf}")

        textes_pages: list[str] = []
        with fitz.open(chemin_pdf) as doc:
            for page in doc:
                textes_pages.append(page.get_text("text", sort=True))
        return textes_pages
