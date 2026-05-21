# Sequence: Batch Data Pipeline

Runs when you execute:

```bash
python -m scripts.run_e2e
```

Entry point: `scripts/run_e2e.py` → `main()`

---

## Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer / CI
    participant E2E as scripts/run_e2e.py
    participant CFG as shared/config
    participant SRC as data/sample/*.json
    participant ING as IngestionPipeline
    participant PII as governance/pii
    participant LIN as LineageTracker
    participant BRZ as data/bronze/*.jsonl
    participant MED as MedallionPipeline
    participant VAL as BronzeValidator
    participant SLV as SilverCleanser + DocumentChunker
    participant GLD as GoldMartBuilder
    participant ART as data/silver + data/gold
    participant VEC as VectorStore
    participant EMB as EmbeddingService
    participant CHR as Chroma (data/vector_store)
    participant SEM as SemanticMetricService
    participant EVA as RAGEvaluator

    Dev->>E2E: python -m scripts.run_e2e
    E2E->>CFG: get_settings()
    CFG-->>E2E: paths (bronze, silver, gold, vector)

    Note over E2E,BRZ: Bronze landing (per source)
    E2E->>SRC: read documents.json
    E2E->>ING: ingest_file("documents", path)
    ING->>PII: mask_payload(each row)
    ING->>BRZ: write bronze/documents.jsonl
    ING->>LIN: record(source → bronze table)

    E2E->>SRC: read transactions.json
    E2E->>ING: ingest_file("transactions", path)
    ING->>BRZ: write bronze/transactions.jsonl

    Note over E2E,ART: Silver + Gold (per source)
    loop documents, transactions
        E2E->>ING: load_bronze(source)
        ING-->>E2E: bronze rows
        E2E->>MED: run(rows, source)
        MED->>VAL: validate_batch(rows)
        alt source has document bodies
            MED->>SLV: cleanse_documents + chunk_batch
            SLV->>ART: silver/*_documents.json, document_chunks.json
        end
        alt source has order amounts
            MED->>GLD: build_segment_revenue + build_total_arr
            GLD->>ART: gold/segment_revenue.json, total_arr.json
            MED->>LIN: record(silver → gold)
        end
    end

    Note over E2E,CHR: Vector indexing
    E2E->>MED: load_chunks()
    MED-->>E2E: DocumentChunk list
    E2E->>VEC: reset() + upsert_chunks(chunks)
    VEC->>EMB: embed(text) per chunk
    VEC->>CHR: upsert ids, embeddings, metadata
    CHR-->>E2E: indexed count

    Note over E2E,EVA: Semantic metrics + smoke eval
    E2E->>SEM: compute_all()
    SEM->>ART: read gold/*.json
    SEM-->>E2E: MetricValue list (printed)
    E2E->>EVA: run(eval cases)
    EVA->>VEC: search + rerank per question
    EVA-->>E2E: pass_rate

    E2E-->>Dev: "Start API: python -m api.main"
```

---

## Takeaways

- **Bronze** is append-only raw landings with PII masked at ingest.
- **Silver** splits into two shapes: knowledge **documents** (then **chunks**) and CRM **orders**.
- **Gold** only builds from orders (ARR totals and segment revenue).
- **Vector index** only indexes document **chunks**, not transaction rows.
- **Semantic metrics** read gold JSON; they do not call the LLM.
