# End-to-End Platform Flow

This document explains how data and user questions move through the **Databricks Semantic AI Platform** from raw files to grounded AI answers.

For step-by-step **sequence diagrams** (who calls whom, in order), see the [Sequence diagrams](#sequence-diagrams) section below.

---

## Two paths through the platform

| Path | When it runs | Purpose |
|------|----------------|---------|
| **Batch data path** | `python -m scripts.run_e2e` (or scheduled jobs) | Load data → medallion layers → vector index → metric values |
| **Interactive path** | User opens UI or calls API after batch path | Ask questions, search documents, read metrics |

The batch path must run **before** the interactive path can return useful answers (otherwise the vector index and gold metrics are empty).

---

## High-level overview

```mermaid
flowchart TB
    subgraph Sources["① Sources"]
        JSON["data/sample/*.json"]
    end

    subgraph Batch["② Batch path — python -m scripts.run_e2e"]
        ING["ingestion/<br/>IngestionPipeline"]
        BRZ[("Bronze<br/>data/bronze/")]
        MED["transformations/<br/>MedallionPipeline"]
        SLV[("Silver<br/>documents, chunks, orders")]
        GLD[("Gold<br/>ARR, segment revenue")]
        SEM["semantic_layer/<br/>SemanticMetricService"]
        VEC["vector_search/<br/>VectorStore + embeddings"]
        CHROMA[("Chroma index<br/>data/vector_store/")]
        EVAL["llmops/evaluation<br/>RAGEvaluator smoke test"]

        JSON --> ING --> BRZ --> MED
        MED --> SLV
        MED --> GLD
        GLD --> SEM
        SLV --> VEC --> CHROMA
        CHROMA --> EVAL
        SEM --> EVAL
    end

    subgraph Runtime["③ Interactive path — python -m api.main"]
        UI["frontend/<br/>Browser UI"]
        API["api/main.py<br/>FastAPI"]
        AGT["agents/<br/>EnterpriseAgent"]
        RAG["rag/<br/>RAGPipeline"]
        LLM["llmops/<br/>inference + guardrails"]

        UI --> API
        API --> AGT
        AGT --> RAG
        RAG --> CHROMA
        RAG --> SEM
        AGT --> LLM
        API --> SEM
    end

    subgraph Gov["Cross-cutting (all stages)"]
        G1["PII masking · lineage · audit"]
    end

    Gov -.-> ING
    Gov -.-> API
```

---

## Batch path — stage by stage

| Step | Module | Input | Output |
|------|--------|-------|--------|
| 1 | `ingestion/sources.py` | JSON files | Raw payloads |
| 2 | `ingestion/pipeline.py` | Payloads | Bronze JSONL + lineage |
| 3 | `transformations/bronze/validator.py` | Bronze rows | Validated rows |
| 4 | `transformations/silver/cleansing.py` | Bronze | Silver documents & orders |
| 5 | `transformations/silver/chunking.py` | Silver documents | Document chunks for RAG |
| 6 | `transformations/gold/business_marts.py` | Silver orders | Gold ARR & segment revenue |
| 7 | `semantic_layer/metrics.py` | Gold JSON | Computed KPI values |
| 8 | `vector_search/embeddings.py` + `store.py` | Chunks | Chroma vector index |
| 9 | `llmops/evaluation.py` | RAG pipeline | Retrieval quality score |

**On disk after batch:** `data/bronze/`, `data/silver/`, `data/gold/`, `data/vector_store/`.

---

## Interactive path — what happens when you click **Ask**

1. Browser sends `POST /ask` with a question and `X-Role` header.
2. FastAPI checks RBAC and writes an audit event.
3. `EnterpriseAgent` plans whether metrics and/or documents are needed.
4. `RAGPipeline` searches Chroma, reranks hits, loads metric values from gold.
5. `PromptBuilder` combines question + context + metrics into one prompt.
6. `LLMInferenceService` generates an answer (stub locally, or OpenAI if configured).
7. `GuardrailService` masks PII and flags weak grounding; telemetry is recorded.
8. JSON response returns to the UI (answer, citations, metrics used, latency).

---

## Sequence diagrams

Detailed **sequence diagrams** (message-by-message) live in separate files so each flow stays readable:

| Diagram | File | Describes |
|---------|------|-----------|
| Batch data pipeline | [sequences/01-batch-data-pipeline.md](sequences/01-batch-data-pipeline.md) | `run_e2e`: ingest → medallion → index → eval |
| User Ask (`/ask`) | [sequences/02-user-ask.md](sequences/02-user-ask.md) | UI → API → agent → RAG → LLM → response |
| Semantic search (`/search`) | [sequences/03-semantic-search.md](sequences/03-semantic-search.md) | Search without full agent/LLM |
| Metrics & feedback | [sequences/04-metrics-and-feedback.md](sequences/04-metrics-and-feedback.md) | `/metrics`, `/metrics/values`, `/feedback` |

---

## How the README architecture maps to code

| README plane | Code folders |
|--------------|--------------|
| Data plane | `ingestion/`, `transformations/`, `semantic_layer/` |
| AI plane | `vector_search/`, `rag/`, `agents/`, `llmops/` |
| Experience | `api/`, `frontend/` |
| Control | `shared/governance/`, `llmops/telemetry.py`, audit logs |

---

## Quick commands

```bash
# 1) Build data + index (batch path)
python -m scripts.run_e2e

# 2) Serve API + UI (interactive path)
python -m api.main
# → http://127.0.0.1:8000
```

See also [GETTING_STARTED.md](GETTING_STARTED.md).
