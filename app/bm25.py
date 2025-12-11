from rank_bm25 import BM25Okapi
import nltk
nltk.download('punkt')

def build_bm25(chunks):
    tokenized = [nltk.word_tokenize(c["text"].lower()) for c in chunks]
    bm25 = BM25Okapi(tokenized)
    return bm25, tokenized

def bm25_search(bm25, tokenized_texts, chunks, query, top_k=10):
    qtok = nltk.word_tokenize(query.lower())
    scores = bm25.get_scores(qtok)
    top_n = sorted(list(enumerate(scores)), key=lambda x: x[1], reverse=True)[:top_k]
    results = []
    for idx, score in top_n:
        results.append({
            "chunk_id": chunks[idx]["chunk_id"],
            "score": float(score),
            "text": chunks[idx]["text"][:500]
        })
    return results
