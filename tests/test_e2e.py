"""
End-to-end tests for medallion pipeline, RAG, and API.
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.dependencies import get_platform
from api.main import app
from ingestion.pipeline import IngestionPipeline
from scripts.run_e2e import main as run_e2e_main
from shared.config import get_settings
from transformations.pipeline import MedallionPipeline


def test_medallion_pipeline(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Bronze → silver → gold produces chunks and revenue marts."""
    monkeypatch.setenv("DSAP_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("DSAP_VECTOR_PERSIST_DIR", str(tmp_path / "vector"))
    get_settings.cache_clear()
    temp_settings = get_settings()

    root = Path(__file__).resolve().parent.parent
    ingestion = IngestionPipeline(settings=temp_settings)
    ingestion.ingest_file("documents", root / "data" / "sample" / "documents.json")
    ingestion.ingest_file("transactions", root / "data" / "sample" / "transactions.json")

    medallion = MedallionPipeline(settings=temp_settings)
    for source in ("documents", "transactions"):
        medallion.run(ingestion.load_bronze(source), source)

    chunks = medallion.load_chunks()
    assert len(chunks) >= 3
    arr = (temp_settings.gold_path() / "total_arr.json").read_text(encoding="utf-8")
    assert "total_arr_usd" in arr


def test_full_e2e_runner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """CLI e2e script completes without error."""
    monkeypatch.setenv("DSAP_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("DSAP_VECTOR_PERSIST_DIR", str(tmp_path / "vector"))
    get_platform.cache_clear()
    run_e2e_main()


def test_api_health_and_ask(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """API returns health and grounded ask responses after indexing."""
    monkeypatch.setenv("DSAP_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("DSAP_VECTOR_PERSIST_DIR", str(tmp_path / "vector"))
    get_platform.cache_clear()
    run_e2e_main()
    get_platform.cache_clear()

    client = TestClient(app)
    health = client.get("/health").json()
    assert health["status"] == "ok"

    response = client.post(
        "/ask",
        json={"question": "What is total ARR?"},
        headers={"X-Role": "analyst"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "answer" in body
    assert body["latency_ms"] >= 0
