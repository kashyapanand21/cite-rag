from sentence_transformers import CrossEncoder

from src import config
from src.retriever import Result


class CrossEncoderReranker:
    def __init__(self, model_name: str = config.RERANK_MODEL):
        self.model = CrossEncoder(model_name)

    def __call__(self, question: str, results: list[Result]) -> list[Result]:
        """Read the question and each chunk together, then sort by the new score."""
        if not results:
            return []
        pairs = [(question, r.chunk.index_text) for r in results]
        for result, score in zip(results, self.model.predict(pairs)):
            result.rerank_score = float(score)
        return sorted(results, key=lambda r: r.rerank_score, reverse=True)