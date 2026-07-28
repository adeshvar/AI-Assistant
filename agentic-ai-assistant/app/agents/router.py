"""Router agent: classifies each query as knowledge-retrieval or database work."""
SYSTEM = (
    "You are a router. Classify the user query. Respond with exactly one word:\n"
    "'sql' if it asks about counts, totals, metrics, or records in the orders database.\n"
    "'retrieval' if it asks about policies, procedures, or documented knowledge."
)

def route(llm, query: str) -> str:
    decision = llm.complete(SYSTEM, query).strip().lower()
    return "sql" if "sql" in decision else "retrieval"
