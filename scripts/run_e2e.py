"""
End-to-end pipeline runner: ingest → medallion → vector index → smoke eval.

Usage:
    python -m scripts.run_e2e
    dsap-e2e   (after pip install -e .)
"""

from pathlib import Path

from ingestion.pipeline import IngestionPipeline
from llmops.evaluation import EvalCase, RAGEvaluator
from rag.pipeline import RAGPipeline
from semantic_layer.metrics import SemanticMetricService
from shared.config import get_settings
from shared.governance.lineage import LineageTracker
from transformations.pipeline import MedallionPipeline
from vector_search.store import VectorStore


def main() -> None:
    """
    Execute the full platform data and AI indexing path.

    Steps:
    1. Ingest sample documents and transactions to bronze
    2. Run silver/gold medallion transforms
    3. Upsert chunks into the vector store
    4. Print semantic metrics and run a retrieval eval
    """
    settings = get_settings()
    root = Path(__file__).resolve().parent.parent
    sample_dir = root / "data" / "sample"
    lineage = LineageTracker()

    ingestion = IngestionPipeline(settings=settings, lineage=lineage)
    print("==> Ingesting sample data to bronze...")
    ingestion.ingest_file("documents", sample_dir / "documents.json")
    ingestion.ingest_file("transactions", sample_dir / "transactions.json")

    medallion = MedallionPipeline(settings=settings, lineage=lineage)
    print("==> Running medallion transforms (silver → gold)...")
    for source in ("documents", "transactions"):
        bronze_rows = ingestion.load_bronze(source)
        outputs = medallion.run(bronze_rows, source)
        for name, path in outputs.items():
            print(f"    {name}: {path}")

    chunks = medallion.load_chunks()
    vector_store = VectorStore(settings=settings)
    vector_store.reset()
    indexed = vector_store.upsert_chunks(chunks)
    print(f"==> Indexed {indexed} chunks in vector store")

    metrics = SemanticMetricService(settings.gold_path())
    print("==> Semantic metric values:")
    for value in metrics.compute_all():
        print(f"    {value.name}={value.value} {value.dimensions}")

    rag = RAGPipeline(vector_store=vector_store, metric_service=metrics)
    evaluator = RAGEvaluator(rag)
    scores = evaluator.run(
        [
            EvalCase("revenue recognition policy", ["revenue", "recognized"]),
            EvalCase("customer health score", ["health", "NPS"]),
            EvalCase("Q1 sales ARR", ["ARR", "deals"]),
        ]
    )
    print(f"==> RAG eval pass_rate={scores['pass_rate']:.0%} ({scores['case_count']} cases)")
    print("==> E2E pipeline complete. Start API: python -m api.main")


if __name__ == "__main__":
    main()
