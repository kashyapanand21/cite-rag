import pytest

from src.assistant import Assistant
from src.generator import format_context
from src.retriever import Result
from src.schemas import Chunk
from src.verifier import may_conflict, missing_numbers


def source(name, text, date="2026-01-01", rerank=5.0):
    chunk = Chunk(name, text, "Refunds", "heading", "doc.md", "faq", date, "public")
    return Result(chunk, score=0.03, rerank_score=rerank)


OLD = source("old", "Refunds are possible for 14 days.", "2024-11-15", rerank=9.0)
NEW = source("new", "Refunds are possible for 30 days.", "2026-02-24", rerank=7.0)


class FakeRetriever:
    reranker = "on"

    def __init__(self, results):
        self.results = results

    def search(self, question, user):
        return self.results


class FakeLLM:
    """Returns prepared answers in order, and the same verdict for every check."""
    def __init__(self, claims=(), found=True, missing="", supported=True,conflict=False, answers=True, second_claims=None):
        first = {"found": found, "claims": list(claims), "missing": missing}
        self.replies = [first]
        if second_claims is not None:
            self.replies.append({**first, "claims": second_claims})
        self.verdict = {"reason": "because", "supported": supported,
                        "conflict": conflict, "answers": answers}
        self.answers, self.checks = 0, 0

    def ask_json(self, system, user, schema):
        if "claims" in schema["properties"]:
            self.answers += 1
            return self.replies[self.answers - 1]
        self.checks += 1
        return self.verdict


def run(llm, results=(OLD, NEW)):
    return Assistant(FakeRetriever(list(results)), llm).answer("How long for a refund?")


def claim(text, *sources):
    return {"text": text, "sources": list(sources)}


def test_newest_source_is_number_one():
    answer = run(FakeLLM([claim("You have 30 days.", 1)]))
    assert answer.found
    assert answer.sources[0].chunk.chunk_id == "new"


def test_wrong_number_is_caught_without_asking_the_llm():
    llm = FakeLLM([claim("You have 14 days.", 1)])  
    answer = run(llm)
    assert not answer.found
    assert "14" in answer.claims[0].citations[0].reason
    assert llm.checks == 0


def test_invented_source_is_caught():
    answer = run(FakeLLM([claim("You have 30 days.", 9)]))
    assert not answer.found


def test_judge_can_reject_a_claim():
    answer = run(FakeLLM([claim("Refunds are free.", 1)], supported=False))
    assert not answer.found
    assert answer.confidence == 0


def test_one_bad_citation_lowers_confidence_but_keeps_the_claim():
    answer = run(FakeLLM([claim("You have 30 days.", 1, 2)]))  
    assert answer.found
    assert answer.breakdown["citations"] == 0.5


def test_claim_without_a_source_is_not_verified():
    assert not run(FakeLLM([claim("You have 30 days.")])).found


def test_bad_retrieval_never_reaches_the_llm():
    llm = FakeLLM()
    answer = run(llm, [source("x", "Something else", rerank=-5.2)])
    assert not answer.found and llm.answers == 0
    assert answer.sources   


def test_llm_can_say_not_found():
    assert not run(FakeLLM(found=False)).found


def test_missing_part_lowers_completeness():
    answer = run(FakeLLM([claim("You have 30 days.", 1)], missing="the fee"))
    assert answer.breakdown["completeness"] == 0.5


@pytest.mark.parametrize("claim_text, source_text, question, expected", [
    ("It retries 6 times", "tries again up to six times", "", set()),
    ("The limit is $25,000", "maximum of $25,000", "", set()),
    ("Refunds cost $5", "arrives in 5 to 10 days", "", {"$5"}),
    ("PL-4002 means too old", "Refund window expired", "What is PL-4002?", set()),
    ("Keys last 48 hours", "remembered for 24 hours", "", {"48"}),
])
def test_missing_numbers(claim_text, source_text, question, expected):
    assert missing_numbers(claim_text, source_text, question) == expected


def test_context_shows_number_date_and_heading():
    assert format_context([NEW]) == ("[1] updated 2026-02-24\n""Refunds\n\nRefunds are possible for 30 days.")



def test_outdated_claim_is_replaced_by_the_newer_one():
    llm = FakeLLM([claim("You have 14 days.", 2)], conflict=True,
                  second_claims=[claim("You have 30 days.", 1)])
    answer = run(llm)
    assert [c.text for c in answer.claims] == ["You have 30 days."]
    assert [r.chunk.chunk_id for r in answer.sources] == ["new"]
    assert answer.conflicts[0].old.chunk.chunk_id == "old"


def test_newest_claim_is_never_called_outdated():
    answer = run(FakeLLM([claim("You have 30 days.", 1)], conflict=True))
    assert answer.found and not answer.conflicts


def test_true_facts_that_miss_the_question_are_not_an_answer():
    answer = run(FakeLLM([claim("You have 30 days.", 1)], answers=False))
    assert not answer.found and answer.confidence == 0


@pytest.mark.parametrize("newer, expected", [
    ("within 30 days", True),       
    ("within 14 days", False),      
    ("returns PL-4002", False),     
    ("from the dashboard", False),  
])
def test_may_conflict(newer, expected):
    assert may_conflict("You have 14 days", newer, "How long?") is expected