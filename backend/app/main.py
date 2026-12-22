from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import Base, SessionLocal, engine, ensure_sqlite_academy_columns
from app.routers import (
    academy,
    assignments,
    auth,
    cms,
    curriculum,
    github,
    mentor,
    notes,
    progression,
    sandbox,
    workspace,
)
from app.seed.seeder import seed_all
from app.utils.redis_client import cache

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Ensure schema exists for local SQLite quick-starts; PostgreSQL deployments run Alembic migrations.
    if settings.database_url.startswith("sqlite"):
        Base.metadata.create_all(bind=engine)
        ensure_sqlite_academy_columns()
    db = SessionLocal()
    try:
        seed_all(db)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="DevPath — Personal Software Engineering OS API",
        version="1.0.0",
        description="Backend API for DevPath curriculum, interactive roadmap, isolated Docker sandbox, AI Socratic mentor, GitHub sync, and mastery progression.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, exc: Exception):
        # Never leak raw internal tracebacks in HTTP responses
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error", "error_type": type(exc).__name__},
        )

    @app.get("/health", tags=["system"])
    def health():
        return {
            "status": "ok",
            "app": settings.app_name,
            "cache": cache.backend_name,
            "openai_configured": settings.openai_configured,
            "github_oauth_configured": settings.github_configured,
        }

    api_prefix = "/api/v1"
    app.include_router(auth.router, prefix=api_prefix)
    app.include_router(curriculum.router, prefix=api_prefix)
    app.include_router(academy.router, prefix=api_prefix)
    app.include_router(notes.router, prefix=api_prefix)
    app.include_router(cms.router, prefix=api_prefix)
    app.include_router(assignments.router, prefix=api_prefix)
    app.include_router(workspace.router, prefix=api_prefix)
    app.include_router(sandbox.router, prefix=api_prefix)
    app.include_router(mentor.router, prefix=api_prefix)
    app.include_router(github.router, prefix=api_prefix)
    app.include_router(progression.router, prefix=api_prefix)

    return app


app = create_app()
