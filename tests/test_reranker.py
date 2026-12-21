from src.reranker import CrossEncoderReranker
from src.retriever import Result
from src.schemas import Chunk


class FakeModel:
    """Gives 1 to text that contains the question, and 0 to the rest."""
    def predict(self, pairs):
        return [float(question in text) for question, text in pairs]


def result(name, section, text):
    chunk = Chunk(name, text, section, "heading", "doc.md", "faq", "2026-01-01", "public")
    return Result(chunk, score=0.03)


def make_reranker():
    reranker = CrossEncoderReranker.__new__(CrossEncoderReranker)   
    reranker.model = FakeModel()
    return reranker


def test_best_match_moves_to_the_top_even_if_only_the_heading_matches():
    results = [
        result("wrong", "Errors > PL-3002", "Not enough money"),
        result("right", "Errors > PL-4002", "The charge is too old"),
    ]
    ranked = make_reranker()("PL-4002", results)
    assert [r.chunk.chunk_id for r in ranked] == ["right", "wrong"]
    assert ranked[0].rerank_score == 1.0


def test_no_results_is_fine():
    assert make_reranker()("anything", []) == []