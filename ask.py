import argparse
import sys

from src import config
from src.assistant import Answer, Assistant
from src.retriever import Retriever
from src.stores import load_index


def show(answer: Answer) -> None:
    if answer.found:
        print("\nANSWER")
        used = set()
        for claim in answer.claims:
            if claim.verified:
                good = [c.number for c in claim.citations if c.supported]
                used.update(good)
                print(f"  {claim.text} {''.join(f'[{n}]' for n in good)}")
        print("\nSOURCES")
        for number in sorted(used):
            chunk = answer.sources[number - 1].chunk
            print(f"  [{number}] {chunk.chunk_id} ({chunk.last_updated})")
    else:
        print("\nI could not find this in the docs. The closest sections are:")
        for r in answer.sources[:3]:
            print(f"  - {r.chunk.source}: {r.chunk.section}")

    problems = [f"{claim.text} [{c.number}]: {c.reason}"
                for claim in answer.claims for c in claim.citations if not c.supported]
    problems += [f"{claim.text}: no source given"
                 for claim in answer.claims if not claim.citations]
    if answer.missing:
        problems.append(f"Not answered by the docs: {answer.missing}")
    if problems:
        print("\nWHAT I COULD NOT VERIFY")
        for problem in problems:
            print(f"  - {problem}")

    if answer.conflicts:
        print("\nOLDER DOCS DISAGREE (not used)")
        for c in answer.conflicts:
            print(f"  - {c.old.chunk.source} ({c.old.chunk.last_updated}): {c.claim}")
            print(f"    newer: {c.new.chunk.source} ({c.new.chunk.last_updated})")

    parts = " x ".join(f"{name} {value:.2f}" for name, value in answer.breakdown.items())
    print(f"\nCONFIDENCE {answer.confidence:.2f}" + (f" = {parts}" if parts else ""))


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask the CiteRAG assistant")
    parser.add_argument("question", nargs="?", help="leave out to ask many questions")
    parser.add_argument("--strategy", choices=config.STRATEGIES, default="heading")
    parser.add_argument("--user", choices=list(config.ACCESS), default="public")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    try:
        index = load_index(args.strategy)
        from src.embedder import Embedder   # slow imports, so only after the index is OK
        from src.llm import LLM
        from src.reranker import CrossEncoderReranker
        assistant = Assistant(Retriever(index, Embedder(), CrossEncoderReranker()), LLM())
        if args.question is not None:
            show(assistant.answer(args.question, args.user))
            return
        while question := input("\nQuestion (Enter to stop): ").strip():
            show(assistant.answer(question, args.user))
    except (EOFError, KeyboardInterrupt):
        pass
    except ValueError as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()