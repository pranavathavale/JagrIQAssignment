import faiss
import numpy as np
import os
import pickle

class FaissStore:
    def __init__(self, dim, index_path="./faiss_index.bin", recreate=False):
        self.index_path = index_path
        self.dim = dim
        if recreate or not os.path.exists(index_path):
            self.index = faiss.IndexFlatIP(dim)  # cosine via normalized vectors or inner-product
            self.ids = []
            self.metadata = []
            self._save()
        else:
            self._load()

    def _save(self):
        faiss.write_index(self.index, self.index_path)
        meta_path = self.index_path + ".meta"
        with open(meta_path, "wb") as f:
            pickle.dump({"ids": self.ids, "metadata": self.metadata}, f)

    def _load(self):
        self.index = faiss.read_index(self.index_path)
        meta_path = self.index_path + ".meta"
        with open(meta_path, "rb") as f:
            data = pickle.load(f)
            self.ids = data["ids"]
            self.metadata = data["metadata"]

    def add(self, vectors, ids, metadatas):
        # normalize if using IP for cosine
        faiss.normalize_L2(vectors)
        self.index.add(vectors)
        self.ids.extend(ids)
        self.metadata.extend(metadatas)
        self._save()

    def search(self, qvec, top_k=10):
        q = np.array([qvec]).astype("float32")
        faiss.normalize_L2(q)
        D, I = self.index.search(q, top_k)
        results = []
        for score, idx in zip(D[0], I[0]):
            if idx == -1:
                continue
            results.append({"score": float(score), "meta": self.metadata[idx], "id": self.ids[idx]})
        return results
