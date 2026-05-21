# Sequence: Metrics & Feedback

Governed metrics and user feedback loops—no vector search or LLM required.

---

## Metrics definitions (`GET /metrics`)

```mermaid
sequenceDiagram
    autonumber
    actor User as Client
    participant API as api/main.py
    participant RBAC as RBACPolicy
    participant SEM as SemanticMetricService
    participant REG as MetricRegistry
    participant YAML as semantic_layer/metrics.yaml

    User->>API: GET /metrics<br/>X-Role: analyst
    API->>RBAC: is_allowed(role, "read_metrics")
    API->>SEM: registry.list_metrics()
    SEM->>REG: load definitions
    REG->>YAML: parse metrics.yaml
    YAML-->>REG: MetricDefinition[]
    REG-->>API: certified KPI metadata
    API-->>User: JSON list (name, label, sql_expression, dimensions)
```

---

## Metric values (`GET /metrics/values`)

```mermaid
sequenceDiagram
    autonumber
    actor User as Client
    participant API as api/main.py
    participant SEM as SemanticMetricService
    participant GLD as data/gold/*.json

    User->>API: GET /metrics/values
    API->>SEM: compute_all()
    SEM->>GLD: read total_arr.json
    SEM->>GLD: read segment_revenue.json
    Note over SEM,GLD: Aggregations already done<br/>in GoldMartBuilder (batch path)
    SEM-->>API: MetricValue[]
    API-->>User: JSON [{ name, value, dimensions }]
```

**Important:** Values are only correct after `python -m scripts.run_e2e` has written gold files from transaction data.

---

## User feedback (`POST /feedback`)

```mermaid
sequenceDiagram
    autonumber
    actor User as User
    participant API as api/main.py
    participant RBAC as RBACPolicy
    participant AUD as AuditLogger
    participant LOG as data/audit.jsonl

    User->>API: POST /feedback { rating, comment, session_id }
    API->>RBAC: is_allowed(role, "feedback")
    alt analyst or admin
        API->>AUD: log_event(api.feedback, body)
        AUD->>LOG: append JSON line
        API-->>User: { status: "received" }
    else
        API-->>User: 403 Forbidden
    end
```

Feedback is stored for **LLMOps** improvement loops (audit trail); it does not retrain models automatically in this demo.
