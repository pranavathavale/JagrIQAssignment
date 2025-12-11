from bm25 import build_bm25
from database import load_all_chunks_from_mongo

BM25 = None
TOKENIZED_CHUNKS = None
ALL_CHUNKS = None

def initialize_bm25():
    global BM25, TOKENIZED_CHUNKS, ALL_CHUNKS

    ALL_CHUNKS = load_all_chunks_from_mongo()

    if not ALL_CHUNKS or len(ALL_CHUNKS) == 0:
        print("⚠️ No chunks found in DB — BM25 not initialized yet.")
        BM25 = None
        TOKENIZED_CHUNKS = None
        return

    BM25, TOKENIZED_CHUNKS = build_bm25(ALL_CHUNKS)
    print(f"✅ BM25 initialized with {len(ALL_CHUNKS)} chunks.")


def get_bm25():
    return BM25, TOKENIZED_CHUNKS, ALL_CHUNKS
