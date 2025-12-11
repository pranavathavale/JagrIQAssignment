from parser import parse_pdf_to_json
from chunker import chunk_text
from text_to_vector_embeddings import  embed_texts
from vector_faiss import FaissStore
from database import save_case, save_chunk_metadata
from config import FAISS_INDEX_PATH, EMBED_MODEL

def ingest_pdf(path):
    case_json = parse_pdf_to_json(path)
    case_id = save_case(case_json)

    chunks = chunk_text(case_json['paragraphs'])
    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)

    dim = embeddings.shape[1]
    faiss_store = FaissStore(dim, index_path=FAISS_INDEX_PATH)

    ids = [f"{case_id}_{c['chunk_id']}" for c in chunks]

    case_citations = case_json.get("citations", [])
    metas = []

    for c in chunks:
        para_id = c["case_paragraph_id"]

        # find citations linked to this paragraph
        chunk_citations = []
        for cit in case_citations:
            if para_id in cit.get("paragraphs", []):
                chunk_citations.append(cit)

        metas.append({
            "chunk_id": c["chunk_id"],
            "case_title": case_json["title"],
            "case_paragraph_id": para_id,
            "text": c["text"][:1000],
            "citations": chunk_citations
        })

    faiss_store.add(embeddings, ids, metas)

    for meta in metas:
        save_chunk_metadata(case_id, meta)

    return {
        "case_id": case_id,
        "title": case_json['title'],
        "num_chunks": len(chunks)
    }
