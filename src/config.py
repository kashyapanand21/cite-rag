import os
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


# Retrieval
CANDIDATES = 20       
FINAL_K = 5           
RRF_K = 60            
DENSE_WEIGHT = 1.0    
SPARSE_WEIGHT = 1.0

ACCESS = {
    "public": ["public"],
    "internal": ["public", "internal"],
}

RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L6-v2"

LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
LLM_MODEL = os.environ.get("LLM_MODEL", "llama3.1:8b")
MIN_RERANK_SCORE = -4.0   