import math
from dataclasses import dataclass, field

from src import config
from src.generator import generate
from src.retriever import Result, Retriever
from src.verifier import Claim, Conflict, answers_question, find_conflicts, verify


@dataclass
class Answer:
    found: bool
    sources: list[Result]              # sources[0] is [1]
    claims: list[Claim] = field(default_factory=list)
    missing: str = ""                  # what the docs did not answer
    confidence: float = 0.0
    breakdown: dict[str, float] = field(default_factory=dict)
    conflicts: list[Conflict] = field(default_factory=list)


def score_confidence(top_rerank: float, claims: list[Claim], missing: str) -> dict[str, float]:
    """Three parts, each from 0 to 1."""
    citations = [c for claim in claims for c in claim.citations]
    return {
        "retrieval": 1 / (1 + math.exp(-top_rerank)),
        "citations": sum(c.supported for c in citations) / len(citations) if citations else 0.0,
        "completeness": 0.5 if missing else 1.0,
    }


class Assistant:
    def __init__(self, retriever: Retriever, llm):
        if retriever.reranker is None:
            raise ValueError("the assistant needs a retriever with a reranker")
        self.retriever = retriever
        self.llm = llm

    def answer(self, question: str, user: str = "public") -> Answer:
        results = self.retriever.search(question, user)
        # Gate 1: nothing relevant, so don't give the LLM a chance to guess
        if not results or results[0].rerank_score < config.MIN_RERANK_SCORE:
            return Answer(found=False, sources=results)

        top_rerank = results[0].rerank_score
        sources = sorted(results, key=lambda r: r.chunk.last_updated, reverse=True)
        conflicts = []
        while True:
            reply = generate(self.llm, question, sources)
            # Gate 2: the LLM read the sources and found no answer
            if not reply["found"]:
                return Answer(found=False, sources=results, missing=reply["missing"],
                              conflicts=conflicts)
            claims = verify(self.llm, question, reply["claims"], sources)
            outdated = find_conflicts(self.llm, question, claims, sources)
            if not outdated:
                break
            # Remove the outdated sources and answer again without them
            conflicts += outdated
            old_ids = {c.old.chunk.chunk_id for c in outdated}
            sources = [r for r in sources if r.chunk.chunk_id not in old_ids]

        # Gate 3: at least one claim must be verified
        # Gate 4: the verified claims must answer this question
        verified = any(claim.verified for claim in claims)
        found = verified and answers_question(self.llm, question, claims)
        breakdown = score_confidence(top_rerank, claims, reply["missing"]) if found else {}
        return Answer(
            found=found,
            sources=sources if found else results,
            claims=claims,
            missing=reply["missing"],
            confidence=math.prod(breakdown.values()) if found else 0.0,
            breakdown=breakdown,
            conflicts=conflicts,
        )