"""
Decisio – Database Layer
SQLAlchemy engine + session factory.
Supports SQLite (default) and PostgreSQL (via DATABASE_URL env var).
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import StaticPool
from .config import settings

# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------
_connect_args: dict = {}
_pool_kwargs: dict = {}

if settings.database_url.startswith("sqlite"):
    # SQLite needs check_same_thread=False for multi-threaded use
    _connect_args = {"check_same_thread": False}
    _pool_kwargs = {"poolclass": StaticPool}
else:
    # PostgreSQL Connection Pooling for Production
    _pool_kwargs = {
        "pool_size": 20,
        "max_overflow": 10,
        "pool_timeout": 30,
        "pool_recycle": 1800, # Recycle connections every 30 min
    }

engine = create_engine(
    settings.database_url,
    connect_args=_connect_args,
    echo=False, # Disable SQL echo in production
    **_pool_kwargs
)

# Enable WAL mode for SQLite (better concurrency)
if settings.database_url.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def set_wal_mode(dbapi_connection, connection_record):
        dbapi_connection.execute("PRAGMA journal_mode=WAL")
        dbapi_connection.execute("PRAGMA foreign_keys=ON")


# ---------------------------------------------------------------------------
# Session
# ---------------------------------------------------------------------------
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency — yields a DB session and closes it after use."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
