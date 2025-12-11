from fastapi import FastAPI
from ingest import ingest_pdf
from search_service import hybrid_search
from bm25_service import initialize_bm25
from config import PDF_FILES
import uvicorn

app = FastAPI(title="LegalTech Judgment POC")

@app.on_event("startup")
def startup_event():
    # Initialize BM25 and load FAISS index ONCE
    initialize_bm25()
    print("🚀 BM25 + FAISS loaded and ready!")
    for pdf in PDF_FILES:
        ingest_pdf(pdf)
    print("✔ All PDFs ingested.")
    print("🔧 Building BM25 index...")
    initialize_bm25()
    print("✔ BM25 ready.")

@app.get("/search")
def search(q: str, top_k: int = 5):
    results = hybrid_search(q, top_k=top_k)
    return {"query": q, "results": results}

if __name__ == "__main__":

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
