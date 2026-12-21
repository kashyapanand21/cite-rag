from dataclasses import dataclass
from typing import Callable

from src import config
from src.schemas import Chunk
from src.stores import Index, tokenize

Hit = tuple[str, float]   


@dataclass
class Result:
    chunk: Chunk
    score: float                     
    dense_rank: int | None = None   
    dense_score: float | None = None
    sparse_rank: int | None = None
    sparse_score: float | None = None 
    rerank_score: float | None = None   


Reranker = Callable[[str, list[Result]], list[Result]]



def dense_search(index: Index, query_vector: list[float],
                 allowed: list[str], k: int) -> list[Hit]:
    """The k chunks closest in meaning."""
    found = index.vectors.query(
        query_embeddings=[query_vector],
        n_results=k,
        where={"access_level": {"$in": allowed}},
        include=["distances"],
    )
    return [(chunk_id, 1 - distance) for chunk_id, distance
            in zip(found["ids"][0], found["distances"][0])]



def sparse_search(index: Index, question: str,
                  allowed: list[str], k: int) -> list[Hit]:
    """The k chunks with the best keyword match."""
    scores = index.bm25.get_scores(tokenize(question))
    hits = [(chunk.chunk_id, float(score))
            for chunk, score in zip(index.chunks, scores)
            if chunk.access_level in allowed and score > 0]
    return sorted(hits, key=lambda hit: hit[1], reverse=True)[:k]




def fuse(dense: list[Hit], sparse: list[Hit],
         dense_weight: float, sparse_weight: float) -> dict[str, float]:
    """Reciprocal Rank Fusion: score = sum of weight / (RRF_K + rank)."""
    fused: dict[str, float] = {}
    for hits, weight in ((dense, dense_weight), (sparse, sparse_weight)):
        for rank, (chunk_id, _) in enumerate(hits, start=1):
            fused[chunk_id] = fused.get(chunk_id, 0) + weight / (config.RRF_K + rank)
    return dict(sorted(fused.items(), key=lambda item: item[1], reverse=True))



class Retriever:
    def __init__(self, index: Index, embedder, reranker: Reranker | None = None):
        self.index = index
        self.embedder = embedder
        self.reranker = reranker
        self.chunks = {c.chunk_id: c for c in index.chunks}

    def search(self, question: str, user: str = "public", k: int = config.FINAL_K,
               dense_weight: float = config.DENSE_WEIGHT,
               sparse_weight: float = config.SPARSE_WEIGHT) -> list[Result]:
        if not question.strip():
            raise ValueError("the question is empty")
        if user not in config.ACCESS:
            raise ValueError(f"user must be one of {list(config.ACCESS)}")
        if min(dense_weight, sparse_weight) < 0 or dense_weight + sparse_weight == 0:
            raise ValueError("weights can't be negative, and one must be above 0")

        allowed = config.ACCESS[user]
        pool = max(k, config.CANDIDATES)
        dense, sparse = [], []
        if dense_weight:
            vector = self.embedder.embed_query(question)
            dense = dense_search(self.index, vector, allowed, pool)
        if sparse_weight:
            sparse = sparse_search(self.index, question, allowed, pool)

        fused = fuse(dense, sparse, dense_weight, sparse_weight)
        results = [Result(self.chunks[i], score) for i, score in fused.items()]
        self._add_details(results, dense, sparse)

        results = results[:pool]
        if self.reranker:
            results = self.reranker(question, results)
        return results[:k]

    @staticmethod
    def _add_details(results: list[Result], dense: list[Hit], sparse: list[Hit]) -> None:
        """Remember what each search said, so we can debug the ranking."""
        by_id = {r.chunk.chunk_id: r for r in results}
        for rank, (chunk_id, score) in enumerate(dense, start=1):
            by_id[chunk_id].dense_rank, by_id[chunk_id].dense_score = rank, score
        for rank, (chunk_id, score) in enumerate(sparse, start=1):
            by_id[chunk_id].sparse_rank, by_id[chunk_id].sparse_score = rank, score