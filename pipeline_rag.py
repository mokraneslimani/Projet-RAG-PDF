# -*- coding: utf-8 -*-
import time
from typing import Dict, Tuple

import config
from src.indexing.chunking_recursive import chunk_text
from src.indexing.hybrid_basic import HybridBasic
from src.llm.LLM import ask_gemini
from src.processing.extracteur_pdf import ExtracteurPDF
from src.processing.pdf_cleaner import (
    detecter_bruit_recurrent,
    filtrer_bruit_pagination,
    limiter_vides,
    lignes_vers_texte,
    texte_vers_lignes,
)


class PipelineRAG:
    """Service RAG: extraction, nettoyage, chunking, retrieval et reponse."""

    def __init__(self) -> None:
        self.extracteur = ExtracteurPDF()
        # key: (pdf_path, chunk_size, chunk_overlap, alpha) -> (retriever, n_chunks, built_at)
        self._cache: Dict[Tuple[str, int, int, float], Tuple[HybridBasic, int, float]] = {}

    def extraire_pages_lignes(self, chemin_pdf: str) -> list[list[str]]:
        pages_textes = self.extracteur.extraire_texte_pages(chemin_pdf)
        return [texte_vers_lignes(texte) for texte in pages_textes]

    def nettoyer_document(self, pages_lignes: list[list[str]]) -> str:
        bruit_recurrent = detecter_bruit_recurrent(pages_lignes)
        pages_nettoyees = []

        for lignes in pages_lignes:
            lignes_filtrees = filtrer_bruit_pagination(lignes, bruit_recurrent)
            texte_page = lignes_vers_texte(lignes_filtrees)
            pages_nettoyees.append(texte_page)

        texte_complet = "\n\n".join(pages_nettoyees)
        return limiter_vides(texte_complet, max_vides_consecutifs=1)

    def construire_chunks_globaux(
        self,
        texte_complet: str,
        taille_chunk: int,
        chevauchement_chunk: int,
    ) -> list[dict]:
        chunks = chunk_text(
            texte_complet,
            chunk_size=taille_chunk,
            chunk_overlap=chevauchement_chunk,
        )
        chunks_document = []
        for i, chunk in enumerate(chunks, start=1):
            chunks_document.append({"page": "global", "chunk_id": i, "text": chunk})
        return chunks_document

    def construire_retriever(
        self,
        chemin_pdf: str,
        taille_chunk: int,
        chevauchement_chunk: int,
        alpha_hybride: float,
    ) -> Tuple[HybridBasic, int]:
        cle_cache = (chemin_pdf, taille_chunk, chevauchement_chunk, float(alpha_hybride))
        if cle_cache in self._cache:
            retriever, n_chunks, _ = self._cache[cle_cache]
            return retriever, n_chunks

        pages_lignes = self.extraire_pages_lignes(chemin_pdf)
        texte_complet = self.nettoyer_document(pages_lignes)
        chunks_document = self.construire_chunks_globaux(
            texte_complet,
            taille_chunk=taille_chunk,
            chevauchement_chunk=chevauchement_chunk,
        )
        retriever = HybridBasic(chunks_document, alpha=float(alpha_hybride))

        self._cache[cle_cache] = (retriever, len(chunks_document), time.time())
        return retriever, len(chunks_document)

    def poser_question(
        self,
        chemin_pdf: str,
        question: str,
        *,
        top_k: int | None = None,
        taille_chunk: int | None = None,
        chevauchement_chunk: int | None = None,
        alpha_hybride: float | None = None,
    ) -> dict:
        top_k = top_k if top_k is not None else config.N_TOP_RESULTATS
        taille_chunk = taille_chunk if taille_chunk is not None else config.TAILLE_CHUNK
        chevauchement_chunk = (
            chevauchement_chunk
            if chevauchement_chunk is not None
            else config.CHEVAUCHEMENT_CHUNK
        )
        alpha_hybride = (
            alpha_hybride if alpha_hybride is not None else config.ALPHA_HYBRIDE
        )

        retriever, n_chunks = self.construire_retriever(
            chemin_pdf=chemin_pdf,
            taille_chunk=taille_chunk,
            chevauchement_chunk=chevauchement_chunk,
            alpha_hybride=alpha_hybride,
        )
        resultats = retriever.search(question, top_k=top_k)
        contextes = [
            f"[page {r['page']} | chunk {r['chunk_id']}]\n{r['text']}"
            for r in resultats
        ]
        reponse = ask_gemini(question, contextes)

        return {
            "answer": reponse,
            "results": resultats,
            "n_chunks": n_chunks,
        }
