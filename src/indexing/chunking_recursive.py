# -*- coding: utf-8 -*-
from langchain_text_splitters import RecursiveCharacterTextSplitter


def build_splitter(
    chunk_size: int = 1200,
    chunk_overlap: int = 150
):
    """
    Crée un splitter récursif avec priorités de séparation propres
    pour des documents académiques.
    """
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",   # paragraphes / titres
            "\n",     # lignes
            ". ",     # phrases
            " ",      # mots
            ""        # fallback caractères
        ],
    )


def chunk_text(text: str, chunk_size: int = 1200, chunk_overlap: int = 150):
    """
    Découpe un texte en chunks récursifs.
    """
    splitter = build_splitter(chunk_size, chunk_overlap)
    return splitter.split_text(text)