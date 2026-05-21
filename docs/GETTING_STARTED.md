# Getting Started

End-to-end guide for running the Databricks Semantic AI Platform locally.

**New to the architecture?** Read [END_TO_END.md](END_TO_END.md) for overview diagrams and [sequences/](sequences/) for step-by-step sequence charts.

**Spreadsheet summary:** [platform-reference.xlsx](platform-reference.xlsx) (6 sheets: Capabilities, Tech Stack, Governance/Security/API/Auth, SLO and Scale Metrics, Crisis and Disaster Recovery, Flow Paths).

## Prerequisites

- Python 3.10+
- pip

## Quick start

```bash
# From repository root
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
pip install -e .

# Run full pipeline: bronze → silver → gold → vector index
python -m scripts.run_e2e

# Start API (http://127.0.0.1:8000)
python -m api.main
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) for the UI or [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) for Swagger.

### Example API calls

```bash
curl http://127.0.0.1:8000/health

curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -H "X-Role: analyst" \
  -d "{\"question\": \"What is total ARR and revenue recognition policy?\"}"

curl http://127.0.0.1:8000/metrics/values -H "X-Role: analyst"
```

## Module map

| Path | Purpose |
|------|---------|
| `ingestion/` | Bronze landing from JSON sources |
| `transformations/` | Medallion bronze → silver → gold |
| `semantic_layer/` | Metrics-as-code (YAML + compute) |
| `vector_search/` | Embeddings + Chroma index |
| `rag/` | Retrieve, rerank, prompt assembly |
| `agents/` | Orchestrated `/ask` workflow |
| `llmops/` | Guardrails, inference, telemetry, eval |
| `api/` | FastAPI endpoints |
| `frontend/` | Minimal web UI |
| `scripts/run_e2e.py` | One-command pipeline runner |

## Optional OpenAI provider

Copy `.env.example` to `.env` and set:

```
OPENAI_API_KEY=sk-...
DSAP_LLM_PROVIDER=openai
```

Without these variables the platform uses a deterministic stub LLM.

## Databricks deployment notes

- Replace local JSON writes in `ingestion/pipeline.py` and `transformations/pipeline.py` with Delta `merge`/`append` in PySpark notebooks or jobs.
- Point `SemanticMetricService` at Databricks SQL metric views instead of `data/gold/*.json`.
- Register the vector index in Databricks Vector Search or an external store (Pinecone/Qdrant) via `vector_search/store.py`.
