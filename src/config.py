from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CLEANED_DIR = ROOT / "data" / "cleaned"
INDEX_DIR = ROOT / "data" / "index"

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
EMBED_BATCH_SIZE = 32

HEADING_MAX_TOKENS = 400
FIXED_SIZE_TOKENS = 300
FIXED_OVERLAP_TOKENS = 50

STRATEGIES = ("heading", "fixed")