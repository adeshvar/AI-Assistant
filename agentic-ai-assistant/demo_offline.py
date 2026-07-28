"""End-to-end demo: runs the full router -> agent -> answer flow offline.

USE_MOCK_LLM=1 python demo_offline.py
Set ANTHROPIC_API_KEY (and unset USE_MOCK_LLM) to run against a real model.
"""
import os, json
os.environ.setdefault("USE_MOCK_LLM", "1")

from app.vectorstore import VectorStore
from app.graph import Assistant

store = VectorStore()
store.add_documents("data/seed_docs")
assistant = Assistant(store, "data/demo.db")

QUERIES = [
    "What is the refund window for electronics?",
    "How many orders are in the database?",
    "What should I do if ingestion lag exceeds 15 minutes?",
    "What are the top categories by revenue?",
]

for q in QUERIES:
    result = assistant.ask(q)
    print(f"\nQ: {q}\n   route={result['route']}")
    if "sql" in result:
        print(f"   sql: {result['sql']}")
        print(f"   rows: {json.dumps(result['rows'][:3])}")
    else:
        print(f"   sources: {result['sources']}")
        print(f"   answer: {result['answer'][:160]}...")
