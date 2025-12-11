from bm25_service import get_bm25
from vector_faiss import FaissStore
from text_to_vector_embeddings import embed_texts
from bm25 import bm25_search
from config import FAISS_INDEX_PATH

faiss_store = None

def get_faiss():
    global faiss_store
    if faiss_store is None:
        # compute embedding dimension using a dummy embedding
        example_emb = embed_texts(["hello"])[0]
        dim = example_emb.shape[0]

        faiss_store = FaissStore(dim, index_path=FAISS_INDEX_PATH)
        print(f"FAISS index loaded with dimension = {dim}")

    return faiss_store


def user_wants_citations(query: str) -> bool:
    keywords = [
        "citation", "citations", "case law", "precedent",
        "authorities cited", "referred cases", "cases referred"
    ]
    q = query.lower()
    return any(k in q for k in keywords)


def hybrid_search(query, top_k=5):
    # ---------------------------
    # 1. BM25 KEYWORD SEARCH
    # ---------------------------
    bm25, tokenized, chunks = get_bm25()
    bm25_results = bm25_search(bm25, tokenized, chunks, query, top_k=top_k)

    # ---------------------------
    # 2. SEMANTIC (FAISS) SEARCH
    # ---------------------------
    store = get_faiss()
    query_vec = embed_texts([query])[0]
    sem_results = store.search(query_vec, top_k=top_k)

    # ---------------------------
    # 3. SCORE NORMALIZATION
    # ---------------------------
    def normalize(scores):
        import numpy as np
        arr = np.array(scores)
        if arr.max() == arr.min():
            return np.zeros_like(arr)
        return (arr - arr.min()) / (arr.max() - arr.min())

    bm25_scores = [r["score"] for r in bm25_results]
    sem_scores = [r["score"] for r in sem_results]

    norm_bm25 = normalize(bm25_scores)
    norm_sem = normalize(sem_scores)

    # ---------------------------
    # 4. FUSION OF RESULTS
    # ---------------------------
    fused = {}

    # Add BM25 results
    for i, r in enumerate(bm25_results):
        fused[r["chunk_id"]] = {
            "chunk_id": r["chunk_id"],
            "bm25": float(norm_bm25[i]),
            "sem": 0.0,
            "text": r["text"],
            "meta": r.get("meta", {})
        }

    # Add FAISS results
    for i, r in enumerate(sem_results):
        # FAISS IDs look like: caseId_chunkId
        cid = r["id"].split("_", 1)[1] if "_" in r["id"] else r["id"]

        text = r["meta"]["text"]
        meta = r["meta"]

        if cid in fused:
            fused[cid]["sem"] = float(norm_sem[i])
        else:
            fused[cid] = {
                "chunk_id": cid,
                "bm25": 0.0,
                "sem": float(norm_sem[i]),
                "text": text,
                "meta": meta
            }

    # Weighted sum: prioritize semantic
    results = []
    include_citations = user_wants_citations(query)

    for cid, v in fused.items():
        score = 0.4 * v["bm25"] + 0.6 * v["sem"]

        result_obj = {
            "chunk_id": cid,
            "score": float(score),
            "text": v["text"]
        }

        if include_citations:
            result_obj["citations"] = v["meta"].get("citations", [])

        results.append(result_obj)

    results = sorted(results, key=lambda x: x["score"], reverse=True)[:top_k]

    return {
        "query": query,
        "results": results,
        "bm25_hits": bm25_results,
        "semantic_hits": sem_results,
    }