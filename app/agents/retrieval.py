"""Retrieval agent: grounds answers in the enterprise document store."""
SYSTEM = (
    "Answer the user's question using ONLY the provided context. "
    "Cite the source filename. If the context is insufficient, say so."
)

def answer(llm, store, query: str) -> dict:
    hits = store.search(query, k=3)
    context = "\n---\n".join(f"[{h['source']}] {h['text']}" for h in hits)
    reply = llm.complete(SYSTEM, f"Context:\n{context}\n\nQuestion: {query}")
    return {"answer": reply, "sources": [h["source"] for h in hits],
            "retrieval_scores": [h["score"] for h in hits]}
