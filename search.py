import argparse
import sys

from src import config
from src.retriever import Result, Retriever
from src.stores import load_index


def show(results: list[Result]) -> None:
    if not results:
        print("  nothing found")
    for place, r in enumerate(results, start=1):
        dense = f"#{r.dense_rank} ({r.dense_score:.3f})" if r.dense_rank else "-"
        sparse = f"#{r.sparse_rank} ({r.sparse_score:.2f})" if r.sparse_rank else "-"
        print(f"\n{place}. {r.chunk.chunk_id}")
        print(f"   rrf {r.score:.4f} | dense {dense} | bm25 {sparse}")
        if r.rerank_score is not None:
            print(f"   rerank {r.rerank_score:.2f}")
        print(f"   {r.chunk.last_updated} | {r.chunk.access_level}")
        print(f"   {' '.join(r.chunk.text.split())[:160]}")




def main() -> None:
    parser = argparse.ArgumentParser(description="Try the CiteRAG retriever")
    parser.add_argument("question", nargs="?", help="leave out to ask many questions")
    parser.add_argument("--strategy", choices=config.STRATEGIES, default="heading")
    parser.add_argument("--user", choices=list(config.ACCESS), default="public")
    parser.add_argument("--k", type=int, default=config.FINAL_K)
    parser.add_argument("--dense-weight", type=float, default=config.DENSE_WEIGHT)
    parser.add_argument("--sparse-weight", type=float, default=config.SPARSE_WEIGHT)
    parser.add_argument("--rerank", action="store_true", help="reorder with a cross-encoder")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")   

    def ask(question: str) -> None:
        show(retriever.search(question, args.user, args.k,args.dense_weight, args.sparse_weight))

    try:
        index = load_index(args.strategy)
        from src.embedder import Embedder   
        reranker = None
        if args.rerank:
            from src.reranker import CrossEncoderReranker
            reranker = CrossEncoderReranker()
        retriever = Retriever(index, Embedder(), reranker)
        if args.question is not None:
            ask(args.question)
            return
        while question := input("\nQuestion (Enter to stop): ").strip():
            ask(question)
    except (EOFError, KeyboardInterrupt):
        pass   
    except ValueError as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()