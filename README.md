# Databricks Semantic AI Platform

Production-grade Databricks AI platform combining Medallion Architecture, Semantic Layer modeling, RAG pipelines, LLMOps, vector search, and agentic AI workflows. Demonstrates scalable Data Engineering, governed AI systems, semantic retrieval, and enterprise AI platform engineering.

---

# Overview

This repository demonstrates an end-to-end enterprise AI-native data platform built using modern Data Engineering, LLMOps, and AI Platform Engineering practices.

The project simulates a real-world production architecture for building:

- AI-ready lakehouse platforms
- Retrieval-Augmented Generation (RAG) systems
- Semantic search applications
- Governed AI workflows
- Agentic AI systems
- Semantic metrics layers
- Enterprise AI APIs

---

# Core Capabilities

| Domain | Features |
|---|---|
| AI / LLM Engineering | RAG, Semantic Search, Prompt Engineering, Agentic AI |
| LLMOps | Evaluation Pipelines, Monitoring, Guardrails, AI Testing |
| Data Engineering | Spark Pipelines, Batch & Streaming ETL, Medallion Architecture |
| Semantic Layer | dbt Semantic Layer, Metrics-as-Code, Governed KPIs |
| AI Platform Engineering | AI APIs, Inference Pipelines, AI Governance |
| Governance | Unity Catalog, RBAC, Lineage, PII Protection |
| Infrastructure | Terraform, Docker, CI/CD, Cloud-Native Deployment |

---

# High-Level Architecture

The platform is organized into three planes that work together: a **data plane** (lakehouse + semantic metrics), an **AI plane** (retrieval, agents, and inference), and a **control plane** (governance, observability, and delivery). Data flows upward through the Medallion layers; AI workloads consume governed gold assets and indexed knowledge; enterprise applications interact only through APIs and policy-enforced surfaces.

```mermaid
flowchart TB
    subgraph Sources["Enterprise Data Sources"]
        SaaS[SaaS / APIs]
        Files[Files / Streams]
        DB[(Operational DBs)]
    end

    subgraph DataPlane["Data Plane — Databricks Lakehouse"]
        direction TB
        Ingest[ingestion/ · Airflow · Spark]
        Bronze[(Bronze · Raw Delta)]
        Silver[(Silver · Cleansed Delta)]
        Gold[(Gold · Semantic + AI Features)]
        Semantic[semantic-layer/ · dbt Metrics]
        Ingest --> Bronze --> Silver --> Gold
        Gold --> Semantic
    end

    subgraph AIPlane["AI Plane — Retrieval & Agents"]
        direction TB
        Chunk[Chunking · Feature Prep]
        Embed[Embedding Jobs]
        Vector[(vector-search/ · Pinecone / Qdrant / Chroma)]
        RAG[rag/ · Hybrid Retrieval · Rerank]
        Agents[agents/ · LangGraph Workflows]
        LLM[LLM Inference · Guardrails]
        Chunk --> Embed --> Vector
        Vector --> RAG
        RAG --> Agents
        Agents --> LLM
    end

    subgraph Experience["Experience Layer"]
        API[api/ · FastAPI]
        UI[frontend/ · Enterprise Apps]
        API --> UI
    end

    subgraph ControlPlane["Control Plane — Cross-Cutting"]
        UC[Unity Catalog · RBAC · Lineage]
        LLMOps[llmops/ · Eval · Monitoring · MLflow]
        CICD[CI/CD · Terraform · Docker]
        OTel[OpenTelemetry · Audit Logs]
    end

    Sources --> Ingest
    Gold --> Chunk
    Semantic --> Agents
    Semantic --> API
    Gold --> API
    Vector --> API
    LLM --> API
    Agents --> API
    RAG --> API

    UC -.-> Bronze
    UC -.-> Silver
    UC -.-> Gold
    UC -.-> Vector
    LLMOps -.-> RAG
    LLMOps -.-> Agents
    LLMOps -.-> LLM
    CICD -.-> DataPlane
    CICD -.-> AIPlane
    OTel -.-> API
```

### Data flow (batch & streaming)

| Stage | Layer | Responsibility | Primary outputs |
|-------|-------|----------------|-----------------|
| 1 | **Ingestion** | Land raw events and files with schema checks | Bronze Delta tables |
| 2 | **Bronze** | Immutable raw store, incremental & streaming loads | Versioned raw datasets |
| 3 | **Silver** | Cleanse, conform, dedupe; prepare text for RAG | Curated entities, document chunks |
| 4 | **Gold** | Business-ready tables, semantic models, AI features | Metrics-ready marts, feature tables |
| 5 | **Semantic** | Governed KPIs and dimensions (metrics-as-code) | Certified business definitions for agents & APIs |
| 6 | **Vector** | Embed chunks and metadata; hybrid index | Retrieval-ready vectors + filters |
| 7 | **RAG / Agents** | Retrieve, rerank, ground, orchestrate tool use | Grounded answers with citations |
| 8 | **API / Apps** | AuthN/Z, rate limits, contract-stable endpoints | `/ask`, `/search`, `/metrics`, `/feedback` |

### Plane responsibilities

| Plane | Scope | Key modules |
|-------|-------|-------------|
| **Data** | Medallion ETL, Delta Lake, dbt semantic models | `ingestion/`, `transformations/`, `semantic-layer/` |
| **AI** | Embeddings, retrieval, agents, prompt orchestration | `vector-search/`, `rag/`, `agents/`, `llmops/` |
| **Experience** | Serving layer for humans and systems | `api/`, `frontend/` |
| **Control** | Security, lineage, evals, IaC, delivery | Unity Catalog, `llmops/`, `infrastructure/`, CI/CD |

### Request path (example: `/ask`)

```text
User / App
    │
    ▼
┌──────────────┐     ┌─────────────────┐     ┌──────────────────┐
│  FastAPI     │────▶│  Agent (Graph)  │────▶│  Hybrid Retrieval │
│  api/        │     │  agents/        │     │  rag/ + vector/   │
└──────┬───────┘     └────────┬────────┘     └────────┬─────────┘
       │                      │                       │
       │                      │         ┌─────────────┴─────────────┐
       │                      │         ▼                           ▼
       │                      │   Vector index              Gold / Semantic
       │                      │   (embeddings)              (metrics + context)
       │                      ▼
       │               ┌──────────────┐
       │               │ LLM +        │
       └──────────────▶│ Guardrails   │──▶ Response + citations + telemetry
                       │ llmops/      │
                       └──────────────┘
```

Governance (Unity Catalog, RBAC, PII masking) applies at every storage and serving boundary. LLMOps hooks (eval suites, token/latency metrics, hallucination checks) run alongside inference—not as an afterthought.

---

# Technology Stack

| Category | Technologies |
|---|---|
| Cloud | AWS / GCP |
| Data Platform | Databricks |
| Storage | Delta Lake |
| Processing | Spark, PySpark |
| Programming | Python, SQL |
| Orchestration | Airflow |
| Semantic Layer | dbt Semantic Layer |
| Vector DB | Pinecone, Qdrant, Chroma |
| LLM Frameworks | LangChain, LangGraph |
| APIs | FastAPI |
| Infrastructure | Terraform, Docker |
| CI/CD | GitHub Actions, GitLab CI |
| Monitoring | MLflow, OpenTelemetry |
| Governance | Unity Catalog |

---

# Repository Structure

```text
databricks-semantic-ai-platform/
│
├── shared/                 # Config, models, governance (PII, RBAC, audit)
├── ingestion/              # Bronze landing pipelines
├── transformations/
│   ├── bronze/             # Schema validation
│   ├── silver/             # Cleansing + RAG chunking
│   └── gold/               # Business marts
├── semantic_layer/         # Metrics-as-code (YAML + service)
├── vector_search/          # Embeddings + Chroma store
├── rag/                    # Retrieve, rerank, prompts
├── agents/                 # Enterprise agent orchestrator
├── llmops/                 # Guardrails, inference, telemetry, eval
├── api/                    # FastAPI (`/ask`, `/search`, `/metrics`, …)
├── frontend/               # Minimal web UI
├── scripts/run_e2e.py      # End-to-end pipeline runner
├── data/sample/            # Sample documents + transactions
├── infrastructure/         # Terraform stubs
├── tests/
└── docs/GETTING_STARTED.md
```

## Quick Start

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
python -m scripts.run_e2e      # ingest → medallion → vector index
python -m api.main             # http://127.0.0.1:8000
```

See [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md) for API examples, optional OpenAI, and Databricks deployment notes.

**End-to-end flow (diagrams):** [docs/END_TO_END.md](docs/END_TO_END.md) · [docs/sequences/](docs/sequences/) (batch pipeline, `/ask`, `/search`, metrics)

**Platform reference (Excel):** [docs/platform-reference.xlsx](docs/platform-reference.xlsx) — Capabilities, Tech Stack, Governance/API/Auth, SLOs, Crisis/DR, Flow Paths (regenerate: `python scripts/build_platform_workbook.py`)

---

# Key Components

## Medallion Architecture

### Bronze Layer
- Raw ingestion
- Schema enforcement
- Incremental ingestion
- Streaming support

### Silver Layer
- Cleansing
- Standardization
- Business transformations
- Chunk generation

### Gold Layer
- Semantic models
- Metrics definitions
- AI-ready datasets
- Curated business entities

---

# RAG Pipeline

The Retrieval-Augmented Generation pipeline includes:

- Document ingestion
- Intelligent chunking
- Embedding generation
- Vector indexing
- Hybrid retrieval
- Reranking
- Prompt orchestration
- Citation grounding

---

# Agentic AI Workflows

Agents can:
- Query semantic datasets
- Retrieve enterprise documents
- Generate summaries
- Trigger workflows
- Orchestrate AI tasks
- Generate business insights

---

# Semantic Layer

This project demonstrates:

- Metrics-as-Code
- Governed KPIs
- Reusable business definitions
- Semantic dimensions
- Centralized metric governance
- AI-consumable business context

---

# Governance & Security

Implemented governance features include:

- Unity Catalog
- RBAC
- Audit logging
- Data lineage
- PII masking
- Secret management
- Encryption standards
- AI governance guardrails

---

# LLMOps

Production AI operationalization includes:

- Prompt versioning
- Evaluation datasets
- Hallucination checks
- Response quality scoring
- Token monitoring
- Latency monitoring
- AI observability
- Automated testing

---

# Example APIs

| Endpoint | Description |
|---|---|
| `/ask` | AI assistant endpoint |
| `/search` | Semantic search |
| `/metrics` | Governed KPI retrieval |
| `/feedback` | User feedback capture |
| `/health` | Platform health checks |

---

# CI/CD & Infrastructure

This repository demonstrates:

- Terraform-based infrastructure provisioning
- Dockerized services
- GitHub Actions / GitLab CI pipelines
- Automated testing
- Deployment workflows
- Infrastructure validation
- AI-augmented SDLC practices

---

# Example Use Cases

- Enterprise AI Assistant
- Semantic Search Platform
- AI Knowledge Management
- Decision Intelligence Platform
- Internal Analytics Copilot
- AI-Powered KPI Exploration
- Governed AI Chat Applications

---

# Skills Demonstrated

## Data Engineering
- Spark
- Distributed Systems
- ETL/ELT
- Batch & Streaming Pipelines
- Medallion Architecture

## AI / LLM Engineering
- RAG
- Semantic Search
- Prompt Engineering
- Agentic Workflows
- Context Engineering

## AI Platform Engineering
- LLMOps
- AI Governance
- AI APIs
- AI Observability

## Infrastructure & DevOps
- Terraform
- Docker
- CI/CD
- Cloud Architecture

## Governance
- Unity Catalog
- Semantic Layer
- RBAC
- Data Lineage

---

# Future Enhancements

- Multi-agent orchestration
- Real-time vector ingestion
- Fine-tuned enterprise models
- Knowledge graph integration
- GPU inference optimization
- AI cost optimization
- Autonomous remediation agents

---

# Author

Production-oriented portfolio project demonstrating enterprise-scale AI Data Engineering, Semantic Layer modeling, LLMOps, and AI Platform Engineering using Databricks and modern cloud-native technologies.