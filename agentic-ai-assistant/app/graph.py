"""Multi-agent orchestration.

Uses LangGraph when installed; otherwise falls back to an equivalent
hand-rolled state machine with the same nodes, so demos and CI never
depend on heavy installs. Both paths share identical node functions.
"""
from app.llm import get_llm
from app.agents import router, retrieval, sql_agent

class Assistant:
    def __init__(self, store, db_path):
        self.llm = get_llm()
        self.store = store
        self.db_path = db_path

    # --- graph nodes -------------------------------------------------
    def node_route(self, state):
        state["route"] = router.route(self.llm, state["query"])
        return state

    def node_retrieval(self, state):
        state["result"] = retrieval.answer(self.llm, self.store, state["query"])
        return state

    def node_sql(self, state):
        state["result"] = sql_agent.answer(self.llm, self.db_path, state["query"])
        return state

    # --- execution ---------------------------------------------------
    def ask(self, query: str) -> dict:
        try:
            return self._ask_langgraph(query)
        except ImportError:
            state = self.node_route({"query": query})
            state = self.node_sql(state) if state["route"] == "sql" else self.node_retrieval(state)
            return {"route": state["route"], **state["result"]}

    def _ask_langgraph(self, query: str) -> dict:
        from langgraph.graph import StateGraph, END
        g = StateGraph(dict)
        g.add_node("route", self.node_route)
        g.add_node("retrieval", self.node_retrieval)
        g.add_node("sql", self.node_sql)
        g.set_entry_point("route")
        g.add_conditional_edges("route", lambda s: s["route"],
                                {"retrieval": "retrieval", "sql": "sql"})
        g.add_edge("retrieval", END)
        g.add_edge("sql", END)
        state = g.compile().invoke({"query": query})
        return {"route": state["route"], **state["result"]}
