"""
Decisio – Global Configuration
Reads settings from environment or .env file.
"""
from pydantic_settings import BaseSettings
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent  # project root


class Settings(BaseSettings):
    app_name: str = "Decisio"
    app_version: str = "1.0.0"
    debug: bool = True

    # Database — defaults to SQLite (zero-config), swap for PostgreSQL via env
    database_url: str = f"sqlite:///{ROOT_DIR}/data/decisio.db"

    # Data paths
    data_dir: Path = ROOT_DIR / "data"
    raw_csv: str = "final_table.csv"

    # ML
    risk_threshold_high: float = 0.65
    risk_threshold_medium: float = 0.40
    stockout_days_threshold: int = 10

    # API
    api_prefix: str = "/api/v1"

    class Config:
        env_file = str(ROOT_DIR / ".env")
        extra = "ignore"


settings = Settings()
