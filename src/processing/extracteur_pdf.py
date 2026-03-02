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

    def extraire_lignes_pages(self, chemin_pdf: str) -> list[list[str]]:
        """
        Retourne une liste de pages, chaque page étant une liste de lignes brutes.

        Args:
            chemin_pdf: Chemin du fichier PDF.
        """
        textes_pages = self.extraire_texte_pages(chemin_pdf)
        return [texte.splitlines() for texte in textes_pages]

    def extraire_texte_complet(self, chemin_pdf: str, separateur_pages: str = "\n\n") -> str:
        """
        Retourne tout le contenu du PDF sous forme d'un texte unique.

        Args:
            chemin_pdf: Chemin du fichier PDF.
            separateur_pages: Séparateur inséré entre deux pages.
        """
        textes_pages = self.extraire_texte_pages(chemin_pdf)
        return separateur_pages.join(textes_pages).strip()
