import numpy as np

from src.indexing.hybrid_basic import HybridBasic, cosine_scores, minmax, tokenize


class DummyModel:
    def __init__(self, query_vec):
        self.query_vec = np.asarray(query_vec, dtype=np.float32)

    def encode(self, texts, normalize_embeddings=True):
        return np.asarray([self.query_vec], dtype=np.float32)


class DummyBM25:
    def __init__(self, scores):
        self.scores = np.asarray(scores, dtype=np.float32)

    def get_scores(self, tokens):
        return self.scores


def test_tokenize_lowercases_and_keeps_words():
    tokens = tokenize("Bonjour, LLM! C'est 2026.")
    assert tokens == ["bonjour", "llm", "c'est", "2026"]


def test_minmax_constant_vector_returns_zeros():
    arr = np.array([5.0, 5.0, 5.0], dtype=np.float32)
    out = minmax(arr)
    assert np.allclose(out, np.array([0.0, 0.0, 0.0], dtype=np.float32))


def test_cosine_scores_matches_dot_product_for_normalized_vectors():
    query = np.array([1.0, 0.0], dtype=np.float32)
    mat = np.array([[1.0, 0.0], [0.6, 0.8]], dtype=np.float32)
    out = cosine_scores(query, mat)
    assert np.allclose(out, np.array([1.0, 0.6], dtype=np.float32))


def test_hybrid_search_returns_expected_top_result_without_model_init():
    chunks = [
        {"page": 1, "chunk_id": 1, "text": "alpha"},
        {"page": 1, "chunk_id": 2, "text": "beta"},
        {"page": 2, "chunk_id": 1, "text": "gamma"},
    ]

    hb = HybridBasic.__new__(HybridBasic)
    hb.alpha = 0.5
    hb.chunks = chunks
    hb.model = DummyModel([1.0, 0.0])
    hb.emb = np.array(
        [
            [1.0, 0.0],
            [0.8, 0.2],
            [0.0, 1.0],
        ],
        dtype=np.float32,
    )
    hb.bm25 = DummyBM25([0.1, 0.9, 0.0])

    results = hb.search("question test", top_k=2)

    assert len(results) == 2
    assert results[0]["chunk_id"] == 2
    assert results[0]["score"] >= results[1]["score"]
