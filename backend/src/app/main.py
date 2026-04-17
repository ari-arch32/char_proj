from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import jobs, projects
from app.services.container import create_container


def create_app() -> FastAPI:
    app = FastAPI(title="Character RAG Platform")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.state.container = create_container()
    app.include_router(projects.router)
    app.include_router(jobs.router)

    @app.get("/health")
    def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
