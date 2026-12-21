import pytest

from src import config
from src.retriever import Retriever, fuse
from src.schemas import Chunk
from src.stores import load_index, save_index


class FakeEmbedder:
    """Every question points in the same direction as the 'refund' chunk."""
    def embed_query(self, question):
        return [1.0, 0.0]


def chunk(name, text, access="public"):
    return Chunk(name, text, "", "heading", "doc.md", "faq", "2026-01-01", access)


@pytest.fixture
def retriever(tmp_path):
    chunks = [
        chunk("refund", "You can return money to a customer"),
        chunk("code", "PL-4002 means refund_window_expired"),
        chunk("payout", "Payouts arrive in two days"),
        chunk("team", "Invite your colleagues"),
        chunk("secret", "Goodwill limit is 500 dollars", access="internal"),
    ]
    vectors = [[1.0, 0.0], [0.0, 1.0], [0.6, 0.8], [-1.0, 0.0], [0.99, 0.14]]
    save_index(chunks, vectors, "heading", tmp_path)
    return Retriever(load_index("heading", tmp_path), FakeEmbedder())


def ids(results):
    return [r.chunk.chunk_id for r in results]


def test_rrf_rewards_chunks_found_by_both():
    fused = fuse([("a", 0.9), ("b", 0.8)], [("b", 7.0), ("c", 5.0)], 1, 1)
    assert list(fused) == ["b", "a", "c"]
    assert fused["b"] == pytest.approx(1 / 62 + 1 / 61)


def test_weights_change_the_order():
    dense, sparse = [("a", 0.9)], [("b", 7.0)]
    assert list(fuse(dense, sparse, 2, 1)) == ["a", "b"]
    assert list(fuse(dense, sparse, 1, 2)) == ["b", "a"]


def test_dense_score_is_cosine_similarity(retriever):
    best = retriever.search("anything", sparse_weight=0)[0]
    assert best.chunk.chunk_id == "refund"
    assert best.dense_score == pytest.approx(1.0, abs=1e-4)
    assert best.sparse_rank is None


def test_bm25_finds_the_exact_code(retriever):
    assert ids(retriever.search("PL-4002", dense_weight=0)) == ["code"]


@pytest.mark.parametrize("weights", [(1, 1), (1, 0), (0, 1)])
def test_public_user_never_sees_internal(retriever, weights):
    question = "goodwill limit 500 dollars"
    public = retriever.search(question, "public", 20, *weights)
    internal = retriever.search(question, "internal", 20, *weights)
    assert "secret" not in ids(public)
    assert "secret" in ids(internal)


def test_filter_runs_before_top_k(retriever, monkeypatch):
    monkeypatch.setattr(config, "CANDIDATES", 2)
    assert ids(retriever.search("x", k=2, sparse_weight=0)) == ["refund", "payout"]


def test_reranker_sees_all_candidates_before_the_cut(retriever):
    retriever.reranker = lambda question, results: results[::-1]
    assert ids(retriever.search("x", k=1, sparse_weight=0)) == ["team"]


@pytest.mark.parametrize("bad", [
    {"question": "  "}, {"question": "x", "user": "admin"},
    {"question": "x", "dense_weight": 0, "sparse_weight": 0},
])
def test_bad_input_is_rejected(retriever, bad):
    with pytest.raises(ValueError):
        retriever.search(**bad)