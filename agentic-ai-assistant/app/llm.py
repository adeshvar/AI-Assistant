"""LLM abstraction: real Anthropic/OpenAI-compatible client, or an offline
mock that follows the same interface so the whole system runs without keys.
"""
import os, re

class MockLLM:
    """Deterministic offline stand-in used for demos and eval CI."""
    def complete(self, system: str, prompt: str) -> str:
        p = prompt.lower()
        if "classify" in system.lower():
            if re.search(r"\b(how many|count|total|average|sum|top|revenue)\b", p):
                return "sql"
            return "retrieval"
        if "sql" in system.lower():
            # naive NL->SQL rules good enough to demo the contract
            if "how many orders" in p:
                return "SELECT COUNT(*) AS n_orders FROM orders"
            if "total revenue" in p:
                return "SELECT ROUND(SUM(order_value),2) AS total_revenue FROM orders"
            if "top" in p and "categor" in p:
                return ("SELECT category, ROUND(SUM(order_value),2) AS revenue "
                        "FROM orders GROUP BY category ORDER BY revenue DESC LIMIT 3")
            return "SELECT COUNT(*) AS n_orders FROM orders"
        # synthesis
        return "Based on the retrieved context: " + prompt[-400:]

class AnthropicLLM:
    def __init__(self, model="claude-sonnet-4-6"):
        import anthropic
        self.client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        self.model = model

    def complete(self, system: str, prompt: str) -> str:
        msg = self.client.messages.create(
            model=self.model, max_tokens=1024, system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in msg.content if b.type == "text")

def get_llm():
    if os.environ.get("USE_MOCK_LLM") == "1" or not os.environ.get("ANTHROPIC_API_KEY"):
        return MockLLM()
    return AnthropicLLM()
