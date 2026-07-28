"""Vector store for enterprise documents.

Uses FAISS + a hash-based embedder by default so the demo has zero heavy
dependencies; swap `embed` for a real embedding model in production.
"""
import hashlib, math, pathlib, re

def embed(text: str, dim: int = 256):
    """Cheap deterministic bag-of-hashed-words embedding (demo/eval use).
    Production: replace with an embedding model endpoint."""
    vec = [0.0] * dim
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
        vec[h % dim] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]

class VectorStore:
    def __init__(self):
        self.chunks, self.vecs, self.meta = [], [], []
        try:
            import faiss, numpy as np
            self._faiss, self._np = faiss, np
            self._index = None
        except ImportError:
            self._faiss = None

    def add_documents(self, folder: str, chunk_size: int = 500):
        for path in sorted(pathlib.Path(folder).glob("*.md")):
            text = path.read_text()
            for i in range(0, len(text), chunk_size):
                chunk = text[i : i + chunk_size]
                self.chunks.append(chunk)
                self.vecs.append(embed(chunk))
                self.meta.append({"source": path.name, "offset": i})
        if self._faiss:
            arr = self._np.array(self.vecs, dtype="float32")
            self._index = self._faiss.IndexFlatIP(arr.shape[1])
            self._index.add(arr)

    def search(self, query: str, k: int = 3):
        q = embed(query)
        if self._faiss and self._index is not None:
            import numpy as np
            scores, idxs = self._index.search(np.array([q], dtype="float32"), k)
            hits = zip(idxs[0].tolist(), scores[0].tolist())
        else:  # pure-python fallback: cosine over normalized vectors
            sims = [(i, sum(a * b for a, b in zip(q, v))) for i, v in enumerate(self.vecs)]
            hits = sorted(sims, key=lambda t: -t[1])[:k]
        return [{"text": self.chunks[i], "score": round(s, 3), **self.meta[i]}
                for i, s in hits if i >= 0]
