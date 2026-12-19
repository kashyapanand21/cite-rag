import argparse
import sys
from pathlib import Path

from src import config
from src.chunkers import chunk_documents
from src.loaders import load_folder, save_cleaned
from src.stores import index_exists, load_index, save_index


def ingest(source: Path, strategies: list[str], rebuild: bool) -> None:
    existing = [s for s in strategies if index_exists(s)]
    if existing and not rebuild:
        raise ValueError(f"index already exists for {existing}. Add --rebuild to replace it")

    documents = load_folder(source)
    save_cleaned(documents, config.CLEANED_DIR)
    print(f"Loaded {len(documents)} documents")

    from src.embedder import Embedder   # slow import, so only after files are OK
    embedder = Embedder()

    for strategy in strategies:
        chunks = chunk_documents(documents, strategy, embedder.get_offsets)
        texts = [c.index_text for c in chunks]
        sizes = [len(embedder.get_offsets(t)) for t in texts]
        print(f"[{strategy}] {len(chunks)} chunks, tokens: smallest {min(sizes)}, "
              f"average {sum(sizes) // len(sizes)}, largest {max(sizes)}")

        # Embed first: if this fails, the old index is still untouched
        vectors = embedder.embed_documents(texts)
        save_index(chunks, vectors, strategy)
        load_index(strategy)   # raises if the two indexes don't match
        print(f"[{strategy}] saved and checked")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the CiteRAG indexes")
    parser.add_argument("--source", type=Path, default=config.RAW_DIR)
    parser.add_argument("--strategy", choices=[*config.STRATEGIES, "all"], default="all")
    parser.add_argument("--rebuild", action="store_true",
                        help="replace indexes that already exist")
    args = parser.parse_args()

    strategies = list(config.STRATEGIES) if args.strategy == "all" else [args.strategy]
    try:
        ingest(args.source, strategies, args.rebuild)
    except ValueError as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()