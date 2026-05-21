# Sequence: Semantic Search (`POST /search`)

Lighter than `/ask`: retrieval and reranking only—no agent planning, no LLM, no guardrails on generated text.

Entry points:
- `api/main.py` → `search()`
- `rag/pipeline.py` → `RAGPipeline.retrieve()`

---

## Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Client
    participant API as api/main.py
    participant RBAC as RBACPolicy
    participant RAG as RAGPipeline
    participant VEC as VectorStore
    participant EMB as EmbeddingService
    participant CHR as Chroma index
    participant RNK as Reranker
    participant TEL as TelemetryCollector

    User->>API: POST /search { query, top_k }<br/>X-Role: analyst | guest

    API->>RBAC: is_allowed(role, "search")
    alt guest or analyst allowed
        RBAC-->>API: true
    else
        API-->>User: 403
    end

    API->>RAG: retrieve(query, top_k)
    RAG->>VEC: search(query, top_k * 2)
    VEC->>EMB: embed(query)
    EMB-->>VEC: query vector
    VEC->>CHR: query_embeddings
    CHR-->>VEC: ids, documents, distances, metadata
    VEC-->>RAG: RetrievalHit[] (similarity scores)

    RAG->>RNK: rerank(query, hits, top_k)
    Note over RNK: Boosts keyword overlap<br/>with vector score
    RNK-->>RAG: fused ranked hits
    RAG-->>API: hits

    API->>TEL: record(endpoint=search, latency)
    API-->>User: SearchResponse { hits }
```

---

## `/ask` vs `/search`

| | `/search` | `/ask` |
|---|-----------|--------|
| Vector retrieval | Yes | Yes |
| Semantic metrics in context | No | Yes |
| LLM answer | No | Yes |
| Guardrails on output | No | Yes |
| Guest role | Allowed | Denied |

Use **search** when you only need relevant document snippets (e.g. building your own UI). Use **ask** for a full grounded natural-language answer.
