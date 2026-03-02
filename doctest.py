# -*- coding: utf-8 -*-
import config
from src.indexing.chunking_recursive import chunk_text
from src.indexing.hybrid_basic import HybridBasic
from src.llm.LLM import ask_gemini
from src.processing.extracteur_pdf import ExtracteurPDF
from src.processing.pdf_cleaner import (
    texte_vers_lignes,
    detecter_bruit_recurrent,
    filtrer_bruit_pagination,
    lignes_vers_texte,
    limiter_vides,
)

def extraire_pages_lignes(pdf_path: str) -> list[list[str]]:
    extracteur = ExtracteurPDF()
    pages_textes = extracteur.extraire_texte_pages(pdf_path)
    return [texte_vers_lignes(texte) for texte in pages_textes]


def nettoyer_document(pages_lines: list[list[str]]) -> str:
    repeated_noise = detecter_bruit_recurrent(pages_lines)
    cleaned_pages = []

    for lines in pages_lines:
        cleaned_lines = filtrer_bruit_pagination(lines, repeated_noise)
        page_text = lignes_vers_texte(cleaned_lines)
        cleaned_pages.append(page_text)

    full_text = "\n\n".join(cleaned_pages)
    return limiter_vides(full_text, max_vides_consecutifs=1)


def construire_chunks_globaux(full_text: str) -> list[dict]:
    chunks = chunk_text(
        full_text,
        chunk_size=config.TAILLE_CHUNK,
        chunk_overlap=config.CHEVAUCHEMENT_CHUNK,
    )
    all_chunks = []
    for i, chunk in enumerate(chunks, start=1):
        all_chunks.append({"page": "global", "chunk_id": i, "text": chunk})
    return all_chunks


def afficher_chunks(all_chunks: list[dict]) -> None:
    print("\n" + "=" * 100)
    print("TOUS LES CHUNKS")
    print("=" * 100)

    for c in all_chunks:
        print("-" * 100)
        print(f"Page {c['page']} | Chunk {c['chunk_id']}")
        print(c["text"])

    print("\nTotal chunks generes :", len(all_chunks))


def boucle_questions(retriever: HybridBasic) -> None:
    while True:
        question = input("\nQuestion (ENTER pour quitter) : ").strip()
        if not question:
            break

        # 1) retrieval hybride
        results = retriever.search(question, top_k=config.N_TOP_RESULTATS)

        # Afficher top chunks
        print("\n" + "=" * 100)
        print("TOP CHUNKS RETROUVES\n")

        for rank, r in enumerate(results, start=1):
            print("-" * 80)
            print(f"Rank #{rank}")
            print(f"Score global : {r['score']:.3f}")
            print(f"Score vectoriel : {r['score_vec']:.3f}")
            print(f"Score BM25 : {r['score_bm25']:.3f}")
            print(f"Page : {r['page']} | Chunk : {r['chunk_id']}")
            print("\nExtrait :")
            print(r["text"][:800])
            print("-" * 80)

        # 2) contexts envoyés au LLM
        contexts = [f"[page {r['page']} | chunk {r['chunk_id']}]\n{r['text']}" for r in results]

        # 3) génération Gemini
        answer = ask_gemini(question, contexts)

        print("\n" + "=" * 100)
        print("Reponse Gemini\n")
        print(answer)
        print("=" * 100)


def main() -> None:
    pages_lines = extraire_pages_lignes(config.CHEMIN_PDF)
    full_text = nettoyer_document(pages_lines)

    print("\n" + "=" * 100)
    print("TEXTE NETTOYÉ COMPLET AVANT CHUNKING")
    print("=" * 100)
    print(full_text)

    all_chunks = construire_chunks_globaux(full_text)
    afficher_chunks(all_chunks)

    retriever = HybridBasic(all_chunks, alpha=config.ALPHA_HYBRIDE)
    boucle_questions(retriever)


if __name__ == "__main__":
    main()
