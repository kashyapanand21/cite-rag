import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

import chromadb
from rank_bm25 import BM25Okapi

from src import config
from src.schemas import Chunk

ADD_BATCH = 1000


@dataclass
class Index:
    """What retrieval will use. bm25 row i always belongs to chunks[i]."""
    chunks: list[Chunk]
    vectors: chromadb.Collection
    bm25: BM25Okapi


def tokenize(text: str) -> list[str]:
    """ "PL-4002" gives ["pl-4002", "pl", "4002"]: whole code plus its parts."""
    tokens = []
    for word in re.findall(r"[a-z0-9]+(?:[-_.,][a-z0-9]+)*", text.lower()):
        tokens.append(word)
        parts = re.split(r"[-_.,]", word)
        if len(parts) > 1:
            tokens.extend(parts)
    return tokens


def build_bm25(chunks: list[Chunk]) -> BM25Okapi:
    return BM25Okapi([tokenize(c.index_text) for c in chunks])


def _client(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(
        path=str(folder / "chroma"),
        settings=chromadb.Settings(anonymized_telemetry=False),
    )


def _name(strategy: str) -> str:
    return f"citerag_{strategy}"


def _chunks_file(strategy: str, folder: Path) -> Path:
    return folder / f"chunks_{strategy}.json"


def index_exists(strategy: str, folder: Path = config.INDEX_DIR) -> bool:
    return _chunks_file(strategy, folder).exists()


def save_index(chunks: list[Chunk], vectors: list[list[float]], strategy: str,
               folder: Path = config.INDEX_DIR) -> None:
    """Replace this strategy's indexes with new ones."""
    if not chunks or len(chunks) != len(vectors):
        raise ValueError(f"{len(chunks)} chunks but {len(vectors)} vectors")

    client = _client(folder)
    chunks_file = _chunks_file(strategy, folder)
    chunks_file.unlink(missing_ok=True)
    if _name(strategy) in [c.name for c in client.list_collections()]:
        client.delete_collection(_name(strategy))

    collection = client.create_collection(
        _name(strategy),
        metadata={"embedding_model": config.EMBEDDING_MODEL},
        configuration={"hnsw": {"space": "cosine"}},
        embedding_function=None,   # we bring our own vectors
    )
    for i in range(0, len(chunks), ADD_BATCH):
        batch = chunks[i:i + ADD_BATCH]
        collection.add(
            ids=[c.chunk_id for c in batch],
            embeddings=vectors[i:i + ADD_BATCH],
            documents=[c.text for c in batch],
            metadatas=[{k: v for k, v in asdict(c).items()
                        if k not in ("chunk_id", "text")} for c in batch],
        )

    # Written last: if this file exists, the whole build finished
    chunks_file.write_text(
        json.dumps([asdict(c) for c in chunks], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_index(strategy: str, folder: Path = config.INDEX_DIR) -> Index:
    """Open both indexes and check that they hold the same chunk IDs."""
    if not index_exists(strategy, folder):
        raise ValueError(f"no {strategy!r} index yet. Run: python ingest.py")

    saved = json.loads(_chunks_file(strategy, folder).read_text(encoding="utf-8"))
    chunks = [Chunk(**c) for c in saved]
    collection = _client(folder).get_collection(_name(strategy), embedding_function=None)

    built_with = collection.metadata["embedding_model"]
    if built_with != config.EMBEDDING_MODEL:
        raise ValueError(f"index was built with {built_with}. Run ingest.py --rebuild")
    if set(collection.get(include=[])["ids"]) != {c.chunk_id for c in chunks}:
        raise ValueError("the two indexes hold different chunks. Run ingest.py --rebuild")

    return Index(chunks, collection, build_bm25(chunks))