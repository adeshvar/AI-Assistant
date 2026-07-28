"""Eval harness: scores routing accuracy, retrieval hit-rate, and SQL shape.

Runs in CI on every prompt/retrieval change. Mirrors the LangSmith pipeline;
LANGCHAIN_API_KEY enables trace upload, otherwise results print locally.
"""
import json, os, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[2]))
os.environ.setdefault("USE_MOCK_LLM", "1")

from app.vectorstore import VectorStore
from app.graph import Assistant

def main():
    cases = json.loads((pathlib.Path(__file__).parent / "eval_cases.json").read_text())
    store = VectorStore(); store.add_documents("data/seed_docs")
    assistant = Assistant(store, "data/demo.db")

    passed = 0
    for c in cases:
        r = assistant.ask(c["query"])
        ok = r["route"] == c["expect_route"]
        if ok and "expect_source" in c:
            ok = c["expect_source"] in r.get("sources", [])
        if ok and "expect_sql_contains" in c:
            ok = c["expect_sql_contains"] in r.get("sql", "").lower()
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {c['query']}")
    print(f"\n{passed}/{len(cases)} eval cases passed")
    sys.exit(0 if passed == len(cases) else 1)

if __name__ == "__main__":
    main()
