"""
Generate docs/platform-reference.xlsx with platform summary sheets.

Usage:
    python scripts/build_platform_workbook.py
"""

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

OUTPUT = Path(__file__).resolve().parent.parent / "docs" / "platform-reference.xlsx"

HEADER_FILL = PatternFill(start_color="1A2332", end_color="1A2332", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF")
WRAP = Alignment(wrap_text=True, vertical="top")


def write_sheet(ws, headers: list[str], rows: list[list]) -> None:
    """Write header row and data rows with basic formatting."""
    ws.append(headers)
    for col in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for row in rows:
        ws.append(row)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = WRAP
    for col in range(1, len(headers) + 1):
        letter = get_column_letter(col)
        max_len = len(headers[col - 1])
        for row in rows:
            val = str(row[col - 1]) if col - 1 < len(row) else ""
            max_len = max(max_len, min(len(val), 60))
        cap = 70 if any(
            k in headers[col - 1]
            for k in ("Achieved", "Notes", "Recovery", "Response", "Prevention", "Detection")
        ) else 50
        ws.column_dimensions[letter].width = min(max_len + 2, cap)
    ws.freeze_panes = "A2"


def sheet_capabilities(wb: Workbook) -> None:
    headers = ["Domain", "Capability", "Description", "Code Module", "Implementation Status"]
    rows = [
        ["AI / LLM Engineering", "RAG", "Retrieve, rerank, and ground answers in enterprise documents", "rag/", "Implemented"],
        ["AI / LLM Engineering", "Semantic Search", "Vector similarity search over document chunks", "vector_search/, api/main.py /search", "Implemented"],
        ["AI / LLM Engineering", "Prompt Engineering", "Grounded prompts with context + metrics blocks", "rag/prompts.py", "Implemented"],
        ["AI / LLM Engineering", "Agentic AI", "Plan → retrieve → generate → guardrail workflow", "agents/orchestrator.py", "Implemented"],
        ["LLMOps", "Evaluation Pipelines", "Retrieval keyword overlap smoke eval", "llmops/evaluation.py", "Implemented"],
        ["LLMOps", "Monitoring", "Latency, tokens, hallucination risk telemetry", "llmops/telemetry.py", "Implemented"],
        ["LLMOps", "Guardrails", "PII masking, empty response handling, grounding notes", "llmops/guardrails.py", "Implemented"],
        ["LLMOps", "AI Testing", "pytest e2e + API integration tests", "tests/", "Implemented"],
        ["Data Engineering", "Medallion Architecture", "Bronze → Silver → Gold promotion", "transformations/", "Implemented (local JSON)"],
        ["Data Engineering", "Batch ETL", "File ingestion and pipeline orchestration", "ingestion/, scripts/run_e2e.py", "Implemented"],
        ["Data Engineering", "Spark Pipelines", "Databricks PySpark job entrypoint", "transformations/databricks_job.py", "Stub (Databricks deploy)"],
        ["Data Engineering", "Streaming ETL", "Streaming-ready bronze design", "ingestion/pipeline.py", "Designed / partial"],
        ["Semantic Layer", "Metrics-as-Code", "YAML metric definitions", "semantic_layer/metrics.yaml", "Implemented"],
        ["Semantic Layer", "Governed KPIs", "total_arr_usd, revenue_by_segment", "semantic_layer/metrics.py", "Implemented"],
        ["Semantic Layer", "dbt Semantic Layer", "Compatible metrics-as-code pattern", "semantic_layer/", "Pattern demonstrated"],
        ["AI Platform Engineering", "AI APIs", "FastAPI REST surface", "api/main.py", "Implemented"],
        ["AI Platform Engineering", "Inference Pipelines", "Stub LLM + optional OpenAI", "llmops/inference.py", "Implemented"],
        ["Governance", "Unity Catalog", "Catalog/schema naming in config", "shared/config.py", "Simulated locally"],
        ["Governance", "RBAC", "Role-based API permissions", "shared/governance/rbac.py", "Implemented"],
        ["Governance", "Lineage", "Ingestion and transform lineage edges", "shared/governance/lineage.py", "Implemented"],
        ["Governance", "PII Protection", "Mask emails/SSN at ingest and output", "shared/governance/pii.py", "Implemented"],
        ["Infrastructure", "Terraform", "Databricks catalog stub", "infrastructure/terraform/", "Stub"],
        ["Infrastructure", "Docker", "API container image", "Dockerfile, docker-compose.yml", "Implemented"],
        ["Infrastructure", "CI/CD", "GitHub Actions test workflow", ".github/workflows/ci.yml", "Implemented"],
        ["Experience", "Web UI", "Minimal ask/metrics demo UI", "frontend/", "Implemented"],
    ]
    ws = wb.create_sheet("Capabilities")
    write_sheet(ws, headers, rows)


def sheet_tech_stack(wb: Workbook) -> None:
    headers = ["Category", "Technology", "Version / Notes", "Used In", "Environment"]
    rows = [
        ["Cloud", "AWS / GCP", "Target deployment clouds", "infrastructure/", "Production"],
        ["Data Platform", "Databricks", "Lakehouse + Workflows", "transformations/databricks_job.py", "Production"],
        ["Storage", "Delta Lake", "Bronze/Silver/Gold tables", "Medallion pipelines", "Production"],
        ["Storage (local)", "JSON / JSONL files", "Demo artifact store", "data/bronze|silver|gold/", "Local dev"],
        ["Processing", "Apache Spark / PySpark", "Distributed transforms", "transformations/", "Production"],
        ["Processing (local)", "Python 3.10+", "In-process pipelines", "All packages", "Local dev"],
        ["Programming", "Python", ">=3.10", "Platform codebase", "All"],
        ["Programming", "SQL", "Metric expressions in YAML", "semantic_layer/metrics.yaml", "All"],
        ["Orchestration", "Apache Airflow", "Scheduled batch (reference)", "ingestion/ (README)", "Production"],
        ["Orchestration (local)", "scripts/run_e2e.py", "Manual/CI batch runner", "scripts/", "Local dev"],
        ["Semantic Layer", "dbt Semantic Layer", "Metrics-as-code pattern", "semantic_layer/", "Production pattern"],
        ["Vector DB", "Chroma", "Persistent local index", "vector_search/store.py", "Local dev"],
        ["Vector DB", "Pinecone / Qdrant", "External vector options", "README / future swap", "Production option"],
        ["LLM Frameworks", "LangChain / LangGraph", "Agent pattern reference", "agents/ (orchestrator style)", "Optional"],
        ["LLM (local)", "Stub inference", "No API key required", "llmops/inference.py", "Local dev"],
        ["LLM (optional)", "OpenAI API", "gpt-4o-mini via env", "llmops/inference.py", "Optional"],
        ["APIs", "FastAPI", ">=0.110", "api/main.py", "All"],
        ["APIs", "Uvicorn", "ASGI server", "api/main.py", "All"],
        ["Data validation", "Pydantic", "v2 models + settings", "shared/models.py, shared/config.py", "All"],
        ["Config", "pydantic-settings", ".env support", "shared/config.py", "All"],
        ["Embeddings (local)", "Hash + NumPy", "Deterministic demo vectors", "vector_search/embeddings.py", "Local dev"],
        ["Infrastructure", "Terraform", ">=1.5", "infrastructure/terraform/", "Production"],
        ["Infrastructure", "Docker", "API image", "Dockerfile", "Production"],
        ["CI/CD", "GitHub Actions", "pytest on push/PR", ".github/workflows/ci.yml", "CI"],
        ["CI/CD", "GitLab CI", "Listed in README", "—", "Optional"],
        ["Monitoring", "MLflow", "Model/experiment tracking", "README / LLMOps", "Production"],
        ["Monitoring", "OpenTelemetry", "Distributed tracing", "README / telemetry", "Production target"],
        ["Monitoring (local)", "JSONL telemetry", "latency, tokens, risk", "data/telemetry.jsonl", "Local dev"],
        ["Governance", "Unity Catalog", "RBAC + lineage on Databricks", "shared/config.py", "Production"],
        ["Testing", "pytest", "Unit + e2e", "tests/", "CI"],
        ["Frontend", "HTML / CSS / JavaScript", "No build step", "frontend/", "Local demo"],
    ]
    ws = wb.create_sheet("Tech Stack")
    write_sheet(ws, headers, rows)


def sheet_governance(wb: Workbook) -> None:
    headers = ["Area", "Control", "Description", "Implementation", "Code / Config Reference"]
    rows = [
        ["Governance", "Unity Catalog", "Central catalog for medallion schemas", "Catalog name in Settings; Delta in prod", "DSAP_CATALOG, shared/config.py"],
        ["Governance", "Data Lineage", "Track upstream → downstream assets", "LineageTracker on ingest/transform", "shared/governance/lineage.py"],
        ["Governance", "Audit Logging", "Append-only JSON audit trail", "API ask/feedback events logged", "shared/governance/audit.py, data/audit.jsonl"],
        ["Security", "PII Masking (ingest)", "Redact email/SSN in bronze payloads", "mask_payload on bronze write", "shared/governance/pii.py, ingestion/pipeline.py"],
        ["Security", "PII Masking (output)", "Redact PII in LLM answers", "GuardrailService.validate_answer", "llmops/guardrails.py"],
        ["Security", "RBAC", "Role-based permissions per endpoint", "analyst, admin, guest roles", "shared/governance/rbac.py"],
        ["Security", "Secret Management", "API keys via environment", "OPENAI_API_KEY, DATABRICKS_TOKEN in .env", ".env.example"],
        ["Security", "Encryption", "At-rest/in-transit (platform standard)", "TLS + cloud KMS in production", "Deployment guide (Databricks/cloud)"],
        ["API", "GET /health", "Liveness and component status", "No auth required", "api/main.py"],
        ["API", "POST /ask", "Grounded AI assistant", "Requires role: analyst or admin", "api/main.py, X-Role header"],
        ["API", "POST /search", "Semantic retrieval only", "Requires role: analyst, admin, or guest", "api/main.py"],
        ["API", "GET /metrics", "Metric definitions (metrics-as-code)", "Requires read_metrics permission", "api/main.py"],
        ["API", "GET /metrics/values", "Computed KPI values from gold", "Requires read_metrics permission", "api/main.py"],
        ["API", "POST /feedback", "User feedback for LLMOps", "Requires role: analyst or admin", "api/main.py"],
        ["Auth", "Mechanism (demo)", "HTTP header X-Role", "Not production OAuth; swap for SSO/JWT", "api/main.py _check_role()"],
        ["Auth", "Role: admin", "ask, search, metrics, feedback, admin", "Full demo permissions", "shared/governance/rbac.py"],
        ["Auth", "Role: analyst", "ask, search, read_metrics, feedback", "Standard business user", "shared/governance/rbac.py"],
        ["Auth", "Role: guest", "search only", "Cannot ask or read metrics", "shared/governance/rbac.py"],
        ["AI Governance", "Hallucination check", "Token overlap risk score", "Logged in telemetry", "llmops/guardrails.py"],
        ["AI Governance", "Grounding note", "Warn when no citations", "Appended to answer text", "llmops/guardrails.py"],
        ["AI Governance", "RAG evaluation", "Keyword retrieval pass rate", "run_e2e smoke eval", "llmops/evaluation.py"],
        ["Compliance", "CORS", "Permissive for local UI demo", "allow_origins *", "api/main.py"],
    ]
    ws = wb.create_sheet("Governance Security API Auth")
    write_sheet(ws, headers, rows)


def sheet_slo(wb: Workbook) -> None:
    headers = [
        "Metric Category",
        "Metric Name",
        "Target SLO / Scale",
        "How Achieved",
        "Measurement Source",
        "Module",
        "Notes (Local vs Production)",
    ]
    rows = [
        [
            "Availability",
            "API uptime",
            "99.9% monthly",
            "Run multiple Uvicorn/K8s replicas behind a load balancer; LB polls GET /health every 30s and removes unhealthy instances; alert on failed checks.",
            "Load balancer health checks",
            "api/main.py /health",
            "Prod: multi-instance behind LB",
        ],
        [
            "Availability",
            "Batch pipeline success rate",
            "99% per scheduled run",
            "Schedule scripts/run_e2e (or Databricks Workflow) with retry policy; mark job failed on exception; PagerDuty/email on consecutive failures; idempotent Delta writes.",
            "Workflow job status",
            "scripts/run_e2e.py",
            "Prod: Databricks Workflows + alerts",
        ],
        [
            "Latency",
            "POST /ask p95",
            "< 3 seconds (stub LLM)",
            "EnterpriseAgent.ask() records wall-clock time in TelemetryCollector; stub LLM avoids network RTT; prod: cache embeddings, limit top_k, async LLM where possible.",
            "TelemetryCollector latency_ms",
            "llmops/telemetry.py",
            "Prod: < 8s with external LLM",
        ],
        [
            "Latency",
            "POST /search p95",
            "< 500 ms",
            "RAGPipeline.retrieve() → single Chroma query + in-process Reranker; no LLM call; keep index on local SSD or managed vector service with HNSW.",
            "Telemetry endpoint=search",
            "llmops/telemetry.py",
            "Scales with vector index size",
        ],
        [
            "Latency",
            "GET /metrics/values p95",
            "< 200 ms",
            "SemanticMetricService reads pre-aggregated gold JSON (total_arr.json, segment_revenue.json); no Spark at request time; prod: serve from SQL warehouse/materialized view.",
            "API timing (add in prod)",
            "api/main.py",
            "Reads small gold JSON locally",
        ],
        [
            "Latency",
            "Batch E2E pipeline",
            "< 5 min (demo data)",
            "Single-machine run: ingest 2 JSON files → medallion → Chroma upsert; duration = CI step timer; prod: parallelize Spark stages and separate index job.",
            "CI job duration",
            "scripts/run_e2e.py",
            "Prod: SLAs per data volume",
        ],
        [
            "Quality",
            "RAG eval pass rate",
            ">= 80% smoke cases",
            "RAGEvaluator runs fixed EvalCase questions after indexing; pass if top hit contains expected keywords; reported as pass_rate at end of run_e2e.",
            "RAGEvaluator.run",
            "llmops/evaluation.py",
            "Expand eval set in prod",
        ],
        [
            "Quality",
            "Hallucination risk score",
            "< 0.5 average on /ask",
            "GuardrailService.check_hallucination_risk() compares answer tokens to retrieved context tokens; lower overlap = higher risk; score logged per request in telemetry.jsonl.",
            "check_hallucination_risk",
            "llmops/guardrails.py",
            "Heuristic; use human eval in prod",
        ],
        [
            "Throughput",
            "Concurrent API requests",
            "100+ RPS (target)",
            "Scale Uvicorn workers or K8s replicas; stateless API; external Chroma/Pinecone handles concurrent queries; load-test with k6/Locust.",
            "Load test",
            "api/ + uvicorn workers",
            "Prod: horizontal pod autoscaling",
        ],
        [
            "Throughput",
            "Documents indexed / hour",
            "10k+ chunks (target)",
            "DocumentChunker → EmbeddingService.embed_chunks → VectorStore.upsert_chunks in batch; prod: Spark mapPartitions embed + bulk upsert to Vector Search.",
            "Embedding job throughput",
            "vector_search/",
            "Prod: Spark + Vector Search",
        ],
        [
            "Throughput",
            "Bronze ingest rows / sec",
            "1k+ (target)",
            "FileSourceConnector / Auto Loader writes append-only bronze Delta; partition by ingest date; prod: structured streaming from Kafka/S3.",
            "Spark streaming metrics",
            "ingestion/",
            "Prod: Auto Loader + Delta",
        ],
        [
            "Scale",
            "Vector index size",
            "1M+ chunks (target)",
            "Chroma PersistentClient locally; prod: Databricks Vector Search or Pinecone with namespaces per domain; shard when collection exceeds vendor limits.",
            "Chroma / Pinecone / DVS",
            "vector_search/",
            "Shard by collection in prod",
        ],
        [
            "Scale",
            "Gold mart tables",
            "TB-scale Delta",
            "GoldMartBuilder aggregates silver orders; prod: Spark groupBy on partitioned Delta gold tables with Z-order on segment/date.",
            "Delta Lake",
            "transformations/gold/",
            "Partition by date/segment",
        ],
        [
            "Cost",
            "LLM tokens per ask p50",
            "< 2k tokens",
            "PromptBuilder caps context to top_k chunks + metric lines; LLMInferenceService returns token estimate; telemetry aggregates tokens field per /ask.",
            "TelemetryCollector tokens",
            "llmops/telemetry.py",
            "Prompt compression in prod",
        ],
        [
            "Cost",
            "Embedding API cost",
            "Budget per 1M chunks",
            "Batch embed all chunks in run_e2e (not per-request); local hash embeddings cost $0; prod: schedule off-peak embed job and monitor cloud invoice.",
            "Cloud billing",
            "vector_search/embeddings.py",
            "Batch embed offline",
        ],
        [
            "Reliability",
            "Error rate /ask",
            "< 1%",
            "FastAPI returns 4xx for RBAC/validation, 5xx only on unhandled errors; prod: retry LLM with backoff, fallback message, circuit breaker on vector/LLM providers.",
            "HTTP 5xx ratio",
            "api/main.py",
            "Retries + circuit breaker in prod",
        ],
        [
            "Observability",
            "Audit log completeness",
            "100% mutating API calls",
            "AuditLogger.log_event() called on POST /ask and POST /feedback before business logic completes; append-only data/audit.jsonl.",
            "audit.jsonl events",
            "shared/governance/audit.py",
            "Ship to SIEM in prod",
        ],
        [
            "Observability",
            "Lineage coverage",
            "100% pipeline outputs",
            "LineageTracker.record() on bronze landing and silver→gold promotion; edges exported via lineage.to_dict(); prod: Unity Catalog automatic lineage.",
            "LineageTracker edges",
            "shared/governance/lineage.py",
            "Unity Catalog lineage in prod",
        ],
        [
            "Data freshness",
            "Gold metrics lag",
            "< 1 hour from source",
            "Re-run medallion batch on schedule (Airflow/Databricks Job); SemanticMetricService reads latest gold files; SLA = now() − last successful gold job timestamp.",
            "Job schedule SLA",
            "Medallion batch",
            "Streaming for near-real-time",
        ],
        [
            "Data freshness",
            "Vector index lag",
            "< 4 hours from silver",
            "After silver chunk file updates, run vector upsert job (full or incremental); SLA = time between silver commit and Chroma upsert completion.",
            "Index job SLA",
            "vector_search/",
            "CDC-driven reindex in prod",
        ],
    ]
    ws = wb.create_sheet("SLO and Scale Metrics")
    write_sheet(ws, headers, rows)


def sheet_crisis_dr(wb: Workbook) -> None:
    headers = [
        "Scenario / Crisis",
        "Severity",
        "Affected Components",
        "Detection Signals",
        "Immediate Response (0–1 hr)",
        "Recovery Steps / Approach",
        "RTO Target",
        "RPO Target",
        "Owner",
        "Prevention & Mitigation",
    ]
    rows = [
        [
            "API service down (single instance)",
            "High",
            "api/, frontend/",
            "/health fails; 5xx spike; users cannot reach UI",
            "Restart Uvicorn/Docker container; roll back last deploy; route traffic to standby replica if available.",
            "1) Confirm /health. 2) Check logs (uvicorn, FastAPI). 3) Redeploy last known-good image from CI artifact. 4) Validate POST /ask with analyst role. 5) Post-incident: add redundant pods + LB health checks.",
            "30 min",
            "0 (stateless API)",
            "Platform / SRE",
            "Multi-instance deploy; blue/green releases; automated health checks in CI smoke test.",
        ],
        [
            "LLM provider outage (OpenAI / external)",
            "Medium",
            "llmops/inference.py, agents/",
            "LLM timeouts; high error rate on /ask; token metrics drop to zero",
            "Flip DSAP_LLM_PROVIDER=stub (or secondary model) via env/config reload; communicate degraded answers to users.",
            "1) Set stub mode in runtime config. 2) Restart API pods. 3) Monitor /ask latency and quality. 4) Restore OpenAI when provider healthy. 5) Optional: queue requests for async retry.",
            "15 min",
            "0",
            "AI Platform",
            "Dual-provider fallback; circuit breaker; cached answers for FAQ queries (future).",
        ],
        [
            "Vector index lost or corrupted",
            "High",
            "vector_search/, data/vector_store/, rag/",
            "/search returns empty; RAG eval pass_rate=0; Chroma errors on query",
            "Disable /ask auto-answers if no citations; run full reindex from silver chunks.",
            "1) Stop API traffic or return 503 on /ask if index empty. 2) Run python -m scripts.run_e2e (or prod index job from silver document_chunks). 3) VectorStore.reset() + upsert_chunks. 4) Run RAGEvaluator smoke cases. 5) Re-enable traffic.",
            "2–4 hr",
            "Last silver chunk snapshot (RPO = last successful medallion run)",
            "Data Engineering",
            "Nightly index snapshots; reproduce index from Delta silver table; monitor collection count.",
        ],
        [
            "Gold / semantic metrics stale or missing",
            "Medium",
            "semantic_layer/, data/gold/, api /metrics/values",
            "Metrics empty; wrong ARR; audit shows failed batch job",
            "Serve /metrics definitions but flag values as stale; rerun medallion gold stage from silver orders.",
            "1) Verify silver_orders.json / Delta silver.orders exists. 2) Re-run MedallionPipeline for transactions source. 3) SemanticMetricService.compute_all() sanity check. 4) Clear API cache if added in prod.",
            "1 hr",
            "Last successful gold job (target < 1 hr lag)",
            "Analytics / Data Eng",
            "Airflow SLA alerts; gold table row-count checks; dependency on silver freshness.",
        ],
        [
            "Bronze / source data loss",
            "Critical",
            "ingestion/, data/bronze/, Delta bronze tables",
            "Missing bronze files; ingest job zero rows; downstream silver empty",
            "Halt promotions to silver; restore bronze from backup or re-ingest from source systems.",
            "1) Identify loss scope (file vs table partition). 2) Restore from S3/ADLS bronze backup or re-run source export. 3) IngestionPipeline.ingest_file with validation. 4) Replay medallion bronze→gold. 5) Reindex vectors if documents affected.",
            "4–24 hr",
            "Bronze backup schedule (e.g. hourly incremental, daily full)",
            "Data Engineering",
            "Immutable bronze append-only; geo-redundant object storage; Delta time travel (retention configured).",
        ],
        [
            "Databricks workspace / cluster unavailable",
            "Critical",
            "transformations/, Delta Lake (prod)",
            "Workflow failures; cannot run Spark jobs; SQL warehouse down",
            "Switch to DR workspace if configured; pause dependent schedules; use read-only replica for queries if available.",
            "1) Confirm Databricks status page / account issue. 2) Fail over jobs to secondary region workspace. 3) Restore Unity Catalog from backup if metadata loss. 4) Replay failed job runs from last checkpoint. 5) Validate gold + index pipelines.",
            "4–8 hr",
            "Depends on Delta replication (minutes–hours)",
            "Data Platform",
            "Multi-region workspace; UC replication; job retry policies; maintain runbooks in docs/.",
        ],
        [
            "Bad deployment (code regression)",
            "Medium",
            "Any Python module, api/",
            "CI passed but production errors spike; tests fail in canary",
            "Rollback container image / git tag; freeze deploys.",
            "1) Roll back to previous release artifact. 2) Run pytest in CI on rollback tag. 3) python -m scripts.run_e2e in staging. 4) Gradual traffic shift. 5) Root-cause in PR.",
            "30 min",
            "0",
            "DevOps",
            "Canary deploy; required e2e in pipeline; feature flags for agent/RAG changes.",
        ],
        [
            "PII or secrets exposure",
            "Critical",
            "shared/governance/pii.py, .env, audit logs",
            "SIEM alert; user report; secrets scanner finding in repo",
            "Rotate keys immediately; block exfil path; preserve audit logs for investigation.",
            "1) Revoke OPENAI_API_KEY / DATABRICKS_TOKEN. 2) Issue new secrets via vault. 3) Scan audit.jsonl and telemetry for leaked fields. 4) Re-run mask_pii on affected bronze exports. 5) Legal/comms per policy.",
            "1 hr (containment)",
            "N/A",
            "Security / Platform",
            "Never commit .env; mask at ingest+output; secret scanning in CI; least-privilege tokens.",
        ],
        [
            "RAG quality crisis (wrong answers, low eval pass rate)",
            "Medium",
            "rag/, llmops/evaluation.py, agents/",
            "pass_rate < threshold; user feedback rating ≤ 2; high hallucination_risk in telemetry",
            "Enable stricter guardrails message; reduce top_k; require citations before answer.",
            "1) Run RAGEvaluator on expanded eval set. 2) Inspect failed cases in Chroma. 3) Re-chunk/re-embed affected documents. 4) Tune reranker or prompt. 5) Temporarily restrict /ask to search-only mode.",
            "4–8 hr",
            "N/A",
            "AI / Data Science",
            "Automated eval gate in CI; human review loop via /feedback; prompt versioning.",
        ],
        [
            "Full platform rebuild (greenfield DR)",
            "Critical",
            "Entire stack",
            "Primary site total loss; no API, data, or index available",
            "Execute DR runbook from clean environment in secondary region.",
            "1) Provision infra (Terraform). 2) Restore Delta bronze/silver/gold from backup. 3) python -m scripts.run_e2e or prod equivalent. 4) Deploy API image; configure DNS. 5) Run health + e2e tests + RAG eval. 6) Direct users to DR URL.",
            "24–48 hr",
            "Last backup boundary (target RPO per tier)",
            "Incident Commander + SRE",
            "Documented runbook; quarterly DR drill; backups tested restore; multi-region object storage.",
        ],
        [
            "Audit / compliance log loss",
            "High",
            "shared/governance/audit.py, data/audit.jsonl",
            "Missing audit file; SIEM ingestion gap",
            "Treat as security incident; enable verbose logging on API; preserve remaining copies.",
            "1) Restore audit.jsonl from backup/replica. 2) Reconcile gaps with load balancer/API gateway logs. 3) Forward to SIEM. 4) Add dual-write to remote store in prod.",
            "2 hr",
            "Audit backup interval",
            "Security",
            "Replicate audit stream to immutable store (S3 + Object Lock); daily integrity check.",
        ],
        [
            "Dependency outage (Chroma, PyPI, GitHub Actions)",
            "Low–Medium",
            "vector_search/, CI/CD",
            "Index errors; CI cannot build; deploy blocked",
            "Use cached wheels/Docker base image; fallback vector backend if abstracted.",
            "1) Use pre-built Docker image from registry. 2) Swap to Pinecone/Qdrant if Chroma down (config change). 3) Manual deploy from last image. 4) Monitor vendor status.",
            "2 hr",
            "0 for API if image cached",
            "DevOps",
            "Vendor-agnostic vector interface; private package mirror; offline CI runners.",
        ],
    ]
    ws = wb.create_sheet("Crisis and Disaster Recovery")
    write_sheet(ws, headers, rows)


def sheet_flow_paths(wb: Workbook) -> None:
    headers = [
        "Flow Path",
        "Step",
        "Stage / Layer",
        "Component",
        "Code Module",
        "Input",
        "Output",
        "Trigger / Command",
    ]
    rows = [
        ["Batch — Full E2E", "1", "Source", "Sample JSON files", "data/sample/", "documents.json, transactions.json", "Raw business payloads", "Manual / CI"],
        ["Batch — Full E2E", "2", "Ingestion", "FileSourceConnector", "ingestion/sources.py", "JSON file", "RawRecord list", "run_e2e"],
        ["Batch — Full E2E", "3", "Bronze", "IngestionPipeline.write_bronze", "ingestion/pipeline.py", "RawRecords", "bronze/*.jsonl + lineage", "run_e2e"],
        ["Batch — Full E2E", "4", "Bronze", "BronzeValidator", "transformations/bronze/validator.py", "Bronze rows", "Validated rows", "MedallionPipeline.run"],
        ["Batch — Full E2E", "5", "Silver", "SilverCleanser", "transformations/silver/cleansing.py", "Bronze payloads", "Documents + orders", "MedallionPipeline.run"],
        ["Batch — Full E2E", "6", "Silver", "DocumentChunker", "transformations/silver/chunking.py", "Silver documents", "document_chunks.json", "MedallionPipeline.run"],
        ["Batch — Full E2E", "7", "Gold", "GoldMartBuilder", "transformations/gold/business_marts.py", "Silver orders", "segment_revenue.json, total_arr.json", "MedallionPipeline.run"],
        ["Batch — Full E2E", "8", "Semantic", "SemanticMetricService.compute_all", "semantic_layer/metrics.py", "Gold JSON", "MetricValue list", "run_e2e"],
        ["Batch — Full E2E", "9", "Vector", "VectorStore.upsert_chunks", "vector_search/store.py", "DocumentChunks", "Chroma index", "run_e2e"],
        ["Batch — Full E2E", "10", "LLMOps", "RAGEvaluator", "llmops/evaluation.py", "RAG pipeline", "pass_rate score", "run_e2e"],
        ["Interactive — Ask", "1", "Experience", "Browser UI", "frontend/app.js", "User question + role", "HTTP POST /ask", "User clicks Ask"],
        ["Interactive — Ask", "2", "API", "FastAPI + RBAC", "api/main.py", "AskRequest + X-Role", "Authorized or 403", "POST /ask"],
        ["Interactive — Ask", "3", "API", "AuditLogger", "shared/governance/audit.py", "Question metadata", "audit.jsonl entry", "POST /ask"],
        ["Interactive — Ask", "4", "Agent", "EnterpriseAgent.plan", "agents/orchestrator.py", "Question text", "needs_metrics / needs_docs", "agent.ask"],
        ["Interactive — Ask", "5", "RAG", "VectorStore.search + Reranker", "rag/pipeline.py", "Query", "Ranked citations", "build_prompt"],
        ["Interactive — Ask", "6", "Semantic", "SemanticMetricService", "semantic_layer/metrics.py", "Gold files", "Metrics in prompt", "build_prompt"],
        ["Interactive — Ask", "7", "RAG", "PromptBuilder", "rag/prompts.py", "Question + hits + metrics", "Grounded prompt", "build_prompt"],
        ["Interactive — Ask", "8", "LLMOps", "LLMInferenceService", "llmops/inference.py", "Prompt", "Answer + tokens", "generate"],
        ["Interactive — Ask", "9", "LLMOps", "GuardrailService", "llmops/guardrails.py", "Raw answer", "Safe answer + risk", "validate_answer"],
        ["Interactive — Ask", "10", "LLMOps", "TelemetryCollector", "llmops/telemetry.py", "Latency, tokens, risk", "telemetry.jsonl", "record"],
        ["Interactive — Ask", "11", "Experience", "API response", "api/main.py", "AskResponse", "JSON to UI", "HTTP 200"],
        ["Interactive — Search", "1", "Experience", "Client", "frontend/ or curl", "query, top_k", "POST /search", "User / integration"],
        ["Interactive — Search", "2", "API", "RBAC search", "api/main.py", "X-Role", "Authorized", "POST /search"],
        ["Interactive — Search", "3", "RAG", "RAGPipeline.retrieve", "rag/pipeline.py", "Query", "SearchResponse hits", "No LLM"],
        ["Interactive — Metrics", "1", "API", "GET /metrics", "api/main.py", "X-Role read_metrics", "MetricDefinition list", "UI or API client"],
        ["Interactive — Metrics", "2", "API", "GET /metrics/values", "api/main.py", "Gold data", "Computed values", "Load Metrics button"],
        ["Interactive — Feedback", "1", "API", "POST /feedback", "api/main.py", "rating, comment", "audit + ack", "User feedback"],
        ["Prerequisite", "—", "—", "Batch before interactive", "docs/END_TO_END.md", "—", "Populated index + gold", "run_e2e before api.main"],
    ]
    ws = wb.create_sheet("Flow Paths")
    write_sheet(ws, headers, rows)


def main() -> None:
    """Build the Excel workbook."""
    wb = Workbook()
    wb.remove(wb.active)
    sheet_capabilities(wb)
    sheet_tech_stack(wb)
    sheet_governance(wb)
    sheet_slo(wb)
    sheet_crisis_dr(wb)
    sheet_flow_paths(wb)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
