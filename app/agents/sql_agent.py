"""SQL agent: natural language -> SQL against the analytics database.

Guardrails: SELECT-only, single statement, table allowlist -- the query is
validated before execution, never trusted directly from the model.
"""
import re, sqlite3

SYSTEM = (
    "Translate the question into a single SQLite SELECT statement over table "
    "orders(order_id, customer_id, order_date, category, order_value, "
    "promised_days, actual_days, review_score). Respond with SQL only."
)

ALLOWED_TABLES = {"orders"}

class UnsafeSQL(Exception):
    pass

def _validate(sql: str):
    s = sql.strip().rstrip(";")
    if ";" in s:
        raise UnsafeSQL("multiple statements")
    if not re.match(r"(?is)^\s*select\b", s):
        raise UnsafeSQL("only SELECT permitted")
    if re.search(r"(?i)\b(insert|update|delete|drop|alter|attach|pragma)\b", s):
        raise UnsafeSQL("mutating keyword found")
    tables = set(re.findall(r"(?i)\bfrom\s+([a-z_][a-z0-9_]*)", s))
    if not tables <= ALLOWED_TABLES:
        raise UnsafeSQL(f"table not allowlisted: {tables - ALLOWED_TABLES}")
    return s

def answer(llm, db_path: str, query: str) -> dict:
    sql = _validate(llm.complete(SYSTEM, query))
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(sql).fetchmany(50)]
    con.close()
    return {"sql": sql, "rows": rows}
