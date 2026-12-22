import re
from dataclasses import dataclass

from src.retriever import Result


@dataclass
class Citation:
    number: int        
    supported: bool
    reason: str


@dataclass
class Claim:
    text: str
    citations: list[Citation]

    @property
    def verified(self) -> bool:
        return any(c.supported for c in self.citations)



NUMBER = re.compile(r"\$?\d+(?:,\d{3})*(?:\.\d+)?%?")
NUMBER_WORDS = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
                "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"}


def numbers_in(text: str) -> set[str]:
    """ "$25,000 in 08 days" gives {"$25000", "8"}. "$5" and "5" are different."""
    return {n.replace(",", "").lstrip("0") or "0" for n in NUMBER.findall(text)}


def missing_numbers(claim: str, source: str, question: str) -> set[str]:
    """Numbers in the claim that are not in the source or the question."""
    words = re.findall(r"[a-z]+", source.lower())
    known = numbers_in(source) | {NUMBER_WORDS[w] for w in words if w in NUMBER_WORDS}
    return numbers_in(claim) - known - numbers_in(question)



JUDGE_SYSTEM = """You check citations. You get a source and a claim.
Set supported to true only if the source clearly states everything in the claim.
Being about the same topic is not enough. Do not use your own knowledge.
Give a short reason first.

Reply in JSON:
{"reason": "...", "supported": true}"""

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {"reason": {"type": "string"}, "supported": {"type": "boolean"}},
    "required": ["reason", "supported"],
    "additionalProperties": False,
}


def check_citation(llm, question: str, claim: str, number: int,sources: list[Result]) -> Citation:
    """Cheap rules first. Ask the LLM only if the rules pass."""
    if not 1 <= number <= len(sources):
        return Citation(number, False, "this source does not exist")

    source = sources[number - 1].chunk.index_text
    missing = missing_numbers(claim, source, question)
    if missing:
        return Citation(number, False, f"not in the source: {', '.join(sorted(missing))}")

    verdict = llm.ask_json(JUDGE_SYSTEM, f"Source:\n{source}\n\nClaim: {claim}", JUDGE_SCHEMA)
    return Citation(number, verdict["supported"], verdict["reason"])


def verify(llm, question: str, raw_claims: list[dict], sources: list[Result]) -> list[Claim]:
    return [
        Claim(raw["text"], [check_citation(llm, question, raw["text"], number, sources)
                            for number in dict.fromkeys(raw["sources"])])
        for raw in raw_claims
    ]



@dataclass
class Conflict:
    claim: str
    old: Result        # the source the claim came from
    new: Result        # a newer source that says something else


CONFLICT_SYSTEM = """You compare a claim from an old document with a newer document.
Set conflict to true only if the newer document gives a different value for the same thing.
If the newer document is about something else, set conflict to false.
Give a short reason first.

Reply in JSON:
{"reason": "...", "conflict": true}"""

CONFLICT_SCHEMA = {
    "type": "object",
    "properties": {"reason": {"type": "string"}, "conflict": {"type": "boolean"}},
    "required": ["reason", "conflict"],
    "additionalProperties": False,
}


def may_conflict(claim: str, newer: str, question: str) -> bool:
    """Cheap test: the newer text has numbers, but not the ones in the claim."""
    newer = re.sub(r"pl-\d+", "", newer, flags=re.IGNORECASE)   # error codes are not values
    return bool(numbers_in(newer) and missing_numbers(claim, newer, question))


def find_conflicts(llm, question: str, claims: list[Claim],
                   sources: list[Result]) -> list[Conflict]:
    """Verified claims that a newer source disagrees with."""
    conflicts = []
    for claim in claims:
        if not claim.verified:
            continue
        cited = [sources[c.number - 1] for c in claim.citations if c.supported]
        old = max(cited, key=lambda r: r.chunk.last_updated)
        for new in sources:
            text = new.chunk.index_text
            if (new.chunk.last_updated <= old.chunk.last_updated
                    or not may_conflict(claim.text, text, question)):
                continue
            prompt = f"Question: {question}\n\nOld claim: {claim.text}\n\nNewer document:\n{text}"
            if llm.ask_json(CONFLICT_SYSTEM, prompt, CONFLICT_SCHEMA)["conflict"]:
                conflicts.append(Conflict(claim.text, old, new))
                break   
    return conflicts



ANSWERS_SYSTEM = """You get a question and some statements.
Set answers to true only if the statements directly answer the question.
True facts about a related topic are not an answer.
Give a short reason first.

Reply in JSON:
{"reason": "...", "answers": true}"""

ANSWERS_SCHEMA = {
    "type": "object",
    "properties": {"reason": {"type": "string"}, "answers": {"type": "boolean"}},
    "required": ["reason", "answers"],
    "additionalProperties": False,
}


def answers_question(llm, question: str, claims: list[Claim]) -> bool:
    statements = "\n".join(f"- {c.text}" for c in claims if c.verified)
    prompt = f"Question: {question}\n\nStatements:\n{statements}"
    return llm.ask_json(ANSWERS_SYSTEM, prompt, ANSWERS_SCHEMA)["answers"]