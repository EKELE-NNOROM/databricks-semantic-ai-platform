# Sequence: User Ask (`POST /ask`)

Runs when a user clicks **Ask** in the UI or calls the API after the batch pipeline has completed.

Entry points:
- `frontend/app.js` → `POST /ask`
- `api/main.py` → `ask()`
- `agents/orchestrator.py` → `EnterpriseAgent.ask()`

---

## Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User as User (Browser)
    participant UI as frontend/app.js
    participant API as api/main.py
    participant RBAC as RBACPolicy
    participant AUD as AuditLogger
    participant AGT as EnterpriseAgent
    participant RAG as RAGPipeline
    participant VEC as VectorStore
    participant RNK as Reranker
    participant SEM as SemanticMetricService
    participant PRM as PromptBuilder
    participant LLM as LLMInferenceService
    participant GRD as GuardrailService
    participant TEL as TelemetryCollector

    User->>UI: Enter question + role, click Ask
    UI->>API: POST /ask { question }<br/>Header X-Role: analyst

    API->>RBAC: is_allowed(role, "ask")
    alt not allowed
        RBAC-->>API: false
        API-->>UI: 403 Forbidden
    end

    API->>AUD: log_event(api.ask, question)
    API->>AGT: ask(question)

    AGT->>AGT: plan(question)<br/>needs_metrics / needs_docs

    AGT->>RAG: build_prompt(question, top_k=5)
    RAG->>VEC: search(query)
    VEC-->>RAG: RetrievalHit[]
    RAG->>RNK: rerank(query, hits)
    RNK-->>RAG: top citations
    RAG->>SEM: compute_all()
    SEM-->>RAG: MetricValue[] (from gold/)
    RAG->>PRM: build(question, hits, metrics)
    PRM-->>RAG: grounded prompt string
    RAG-->>AGT: prompt, citations, metrics

    AGT->>LLM: generate(prompt, citations)
    alt DSAP_LLM_PROVIDER=openai + API key
        LLM->>LLM: OpenAI chat completion
    else local default
        LLM->>LLM: stub summary from context
    end
    LLM-->>AGT: answer, token estimate

    AGT->>GRD: validate_answer(answer, has_citations)
    GRD->>GRD: mask_pii(answer)
    GRD-->>AGT: safe_answer
    AGT->>GRD: check_hallucination_risk(answer, context)
    GRD-->>AGT: risk score

    AGT->>TEL: record(latency, tokens, risk)
    AGT-->>API: AskResponse(answer, citations, metrics_used, latency_ms)
    API-->>UI: JSON 200
    UI-->>User: Display response panel
```

---

## Takeaways

- **RBAC** runs before any AI work; guests cannot use `/ask` in the default policy.
- **Retrieval and metrics** happen before the LLM sees the question (grounded RAG).
- **Guardrails** run after generation, not before retrieval.
- The response always includes **citations** (chunk ids + text) when retrieval succeeded.
