from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_texts(texts):
    embs = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return embs.astype("float32")
