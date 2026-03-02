# -*- coding: utf-8 -*-
import re
from typing import List, Dict, Any

import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer


# Modèle embeddings (multilingue, léger, stable)
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

_TOKEN_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9']+")

def tokenize(text: str) -> List[str]:
    return _TOKEN_RE.findall(text.lower())

def minmax(x: np.ndarray) -> np.ndarray:
    if x.size == 0:
        return x.astype(np.float32)
    mn, mx = float(x.min()), float(x.max())
    if mx - mn < 1e-12:
        return np.zeros_like(x, dtype=np.float32)
    return ((x - mn) / (mx - mn)).astype(np.float32)

def cosine_scores(query_vec: np.ndarray, mat: np.ndarray) -> np.ndarray:
    """
    cosine(query, each row of mat). mat et query doivent être normalisés.
    """
    return (mat @ query_vec).astype(np.float32)


class HybridBasic:
    """
    Hybride minimal:
    - Vector: embeddings + cosine
    - Lexical: BM25
    - Fusion: score = alpha*vec + (1-alpha)*bm25
    """

    def __init__(self, chunks: List[Dict[str, Any]], alpha: float = 0.6):
        self.alpha = float(alpha)
        self.chunks = chunks
        self.texts = [c["text"] for c in chunks]

        # BM25
        self.tokens = [tokenize(t) for t in self.texts]
        self.bm25 = BM25Okapi(self.tokens)

        # Embeddings
        self.model = SentenceTransformer(MODEL_NAME)
        emb = self.model.encode(self.texts, normalize_embeddings=True, show_progress_bar=True)
        self.emb = np.asarray(emb, dtype=np.float32)  # (N, D) normalisé

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        # --- Vector scores ---
        qv = self.model.encode([query], normalize_embeddings=True)
        qv = np.asarray(qv[0], dtype=np.float32)  # (D,)
        vec = cosine_scores(qv, self.emb)         # (N,)

        # --- BM25 scores ---
        bm = np.asarray(self.bm25.get_scores(tokenize(query)), dtype=np.float32)

        # --- Normalize + fuse ---
        vec_n = minmax(vec)
        bm_n = minmax(bm)
        fused = self.alpha * vec_n + (1.0 - self.alpha) * bm_n

        # --- Top k ---
        idxs = np.argsort(-fused)[:top_k]
        results = []
        for i in idxs:
            c = self.chunks[int(i)]
            results.append({
                "score": float(fused[int(i)]),
                "score_vec": float(vec_n[int(i)]),
                "score_bm25": float(bm_n[int(i)]),
                "page": c.get("page"),
                "chunk_id": c.get("chunk_id"),
                "text": c.get("text"),
            })
        return results