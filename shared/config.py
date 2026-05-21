"""
Application configuration loaded from environment variables.

Uses ``pydantic-settings`` so local, Docker, and Databricks deployments
share one configuration surface.
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Runtime settings for the semantic AI platform.

    Attributes:
        env: Deployment environment label (``local``, ``dev``, ``prod``).
        data_dir: Root directory for medallion parquet/json artifacts.
        vector_persist_dir: Chroma persistence path for vector indexes.
        llm_provider: ``stub`` or ``openai`` inference backend.
        llm_model: Model name when using OpenAI.
        openai_api_key: Optional API key for live LLM calls.
        catalog: Unity Catalog name (simulated locally).
        bronze_schema: Bronze schema/database name.
        silver_schema: Silver schema/database name.
        gold_schema: Gold schema/database name.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    env: str = Field(default="local", alias="DSAP_ENV")
    data_dir: Path = Field(default=Path("./data"), alias="DSAP_DATA_DIR")
    vector_persist_dir: Path = Field(
        default=Path("./data/vector_store"),
        alias="DSAP_VECTOR_PERSIST_DIR",
    )
    llm_provider: str = Field(default="stub", alias="DSAP_LLM_PROVIDER")
    llm_model: str = Field(default="gpt-4o-mini", alias="DSAP_LLM_MODEL")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")

    catalog: str = Field(default="dsap_catalog", alias="DSAP_CATALOG")
    bronze_schema: str = Field(default="bronze", alias="DSAP_BRONZE_SCHEMA")
    silver_schema: str = Field(default="silver", alias="DSAP_SILVER_SCHEMA")
    gold_schema: str = Field(default="gold", alias="DSAP_GOLD_SCHEMA")

    def bronze_path(self) -> Path:
        """Return the on-disk bronze layer directory."""
        return self.data_dir / "bronze"

    def silver_path(self) -> Path:
        """Return the on-disk silver layer directory."""
        return self.data_dir / "silver"

    def gold_path(self) -> Path:
        """Return the on-disk gold layer directory."""
        return self.data_dir / "gold"

    def semantic_path(self) -> Path:
        """Return the on-disk semantic metrics export directory."""
        return self.data_dir / "semantic"


@lru_cache
def get_settings() -> Settings:
    """
    Return a cached ``Settings`` instance.

    Returns:
        Singleton settings object for the process.
    """
    settings = Settings()
    for path in (
        settings.data_dir,
        settings.vector_persist_dir,
        settings.bronze_path(),
        settings.silver_path(),
        settings.gold_path(),
        settings.semantic_path(),
    ):
        path.mkdir(parents=True, exist_ok=True)
    return settings
