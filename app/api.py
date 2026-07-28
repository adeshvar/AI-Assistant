"""JWT-secured API serving the assistant.

In the full deployment this sits behind the Spring Boot + TypeScript gateway;
the service itself still verifies tokens (defense in depth).
"""
import os, time
from fastapi import FastAPI, Depends, HTTPException, Header
import jwt

from app.vectorstore import VectorStore
from app.graph import Assistant

SECRET = os.environ.get("JWT_SECRET", "dev-secret-change-me")
app = FastAPI(title="Enterprise Agentic Assistant")

store = VectorStore()
store.add_documents(os.environ.get("DOCS_DIR", "data/seed_docs"))
assistant = Assistant(store, os.environ.get("DB_PATH", "data/demo.db"))

def require_token(authorization: str = Header(...)):
    try:
        token = authorization.removeprefix("Bearer ").strip()
        claims = jwt.decode(token, SECRET, algorithms=["HS256"])
    except Exception:
        raise HTTPException(401, "invalid token")
    if claims.get("exp", 0) < time.time():
        raise HTTPException(401, "token expired")
    return claims

@app.post("/ask")
def ask(payload: dict, claims=Depends(require_token)):
    result = assistant.ask(payload["query"])
    result["user"] = claims.get("sub")
    return result

@app.get("/healthz")
def health():
    return {"ok": True, "chunks_indexed": len(store.chunks)}
