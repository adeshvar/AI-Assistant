# Enterprise Agentic AI Assistant

Multi-agent RAG system: a router agent classifies each query and dispatches to
either a retrieval agent (FAISS vector store over enterprise docs) or a SQL
agent (natural language -> guarded SQL against the analytics DB). Deployed on
AWS ECS Fargate via Terraform behind a JWT-secured API.

## Run the full flow offline (no API keys)

```bash
python data/seed_db.py
USE_MOCK_LLM=1 python demo_offline.py     # end-to-end: route -> agent -> answer
USE_MOCK_LLM=1 python app/eval/run_evals.py   # 5-case eval suite
```

Set `ANTHROPIC_API_KEY` to switch every agent to a real model -- the code
paths are identical; only `app/llm.py` changes behavior.

## Serve the API

```bash
pip install -r requirements.txt
uvicorn app.api:app --port 8080
# POST /ask with Authorization: Bearer <HS256 JWT signed with JWT_SECRET>
```

## Design notes

- **Guarded SQL**: the model's SQL is validated (SELECT-only, single
  statement, table allowlist) before execution -- never trusted directly.
- **Graceful degradation**: LangGraph orchestrates when installed; an
  equivalent fallback state machine keeps demos and CI dependency-light.
- **Evals as CI**: `run_evals.py` scores routing accuracy, retrieval
  hit-rate, and SQL shape; a failing case fails the build.
- **Secrets** come from AWS Secrets Manager via task-role-scoped IAM.
