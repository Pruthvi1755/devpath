from collections.abc import Generator

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

settings = get_settings()

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine_kwargs = {"pool_pre_ping": True, "future": True}
if settings.database_url.startswith("sqlite"):
    engine_kwargs["connect_args"] = connect_args

engine = create_engine(settings.database_url, **engine_kwargs)

if settings.database_url.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def ensure_sqlite_academy_columns() -> None:
    """Idempotently add newly introduced columns on pre-existing local SQLite databases."""
    if not settings.database_url.startswith("sqlite"):
        return
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())
    alter_stmts: list[str] = []

    if "topics" in existing_tables:
        cols = {c["name"] for c in inspector.get_columns("topics")}
        if "phase_number" not in cols:
            alter_stmts.append("ALTER TABLE topics ADD COLUMN phase_number INTEGER NOT NULL DEFAULT 1")
        if "phase_title" not in cols:
            alter_stmts.append("ALTER TABLE topics ADD COLUMN phase_title VARCHAR(120) NOT NULL DEFAULT 'Developer Foundations'")
        if "is_parallel" not in cols:
            alter_stmts.append("ALTER TABLE topics ADD COLUMN is_parallel BOOLEAN NOT NULL DEFAULT 0")
        if "is_optional" not in cols:
            alter_stmts.append("ALTER TABLE topics ADD COLUMN is_optional BOOLEAN NOT NULL DEFAULT 0")
        if "publication_status" not in cols:
            alter_stmts.append("ALTER TABLE topics ADD COLUMN publication_status VARCHAR(24) NOT NULL DEFAULT 'published'")

    if "subtopic_progress" in existing_tables:
        cols = {c["name"] for c in inspector.get_columns("subtopic_progress")}
        if "status" not in cols:
            alter_stmts.append("ALTER TABLE subtopic_progress ADD COLUMN status VARCHAR(24) NOT NULL DEFAULT 'not_started'")
        if "verified" not in cols:
            alter_stmts.append("ALTER TABLE subtopic_progress ADD COLUMN verified BOOLEAN NOT NULL DEFAULT 0")

    if alter_stmts:
        with engine.begin() as conn:
            for stmt in alter_stmts:
                conn.execute(text(stmt))


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
