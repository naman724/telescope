from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from telescope_gtm.db import init_db
from telescope_gtm.pipeline.runner import run_materialization
from telescope_gtm.repository import (
    company_count,
    get_activation_items,
    get_company_detail,
    latest_run,
    list_companies,
    write_feedback,
)


class FeedbackRequest(BaseModel):
    company_id: str
    action: str = Field(pattern="^(accepted|rejected|snoozed|note)$")
    note: str = ""
    actor: str = "partner"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    if company_count() == 0:
        run_materialization()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Telescope Construction GTM Engine",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/companies")
    def companies(
        search: str | None = None,
        niche: str | None = None,
        min_score: float | None = Query(default=None, ge=0, le=100),
    ) -> list[dict]:
        return list_companies(search=search, niche=niche, min_score=min_score)

    @app.get("/api/companies/{company_id}")
    def company_detail(company_id: str) -> dict:
        detail = get_company_detail(company_id)
        if not detail:
            raise HTTPException(status_code=404, detail="Company not found")
        return detail

    @app.get("/api/activation")
    def activation() -> list[dict]:
        return get_activation_items()

    @app.post("/api/feedback")
    def feedback(payload: FeedbackRequest) -> dict:
        if not get_company_detail(payload.company_id):
            raise HTTPException(status_code=404, detail="Company not found")
        return write_feedback(payload.company_id, payload.action, payload.note, payload.actor)

    @app.get("/api/runs/latest")
    def latest_pipeline_run() -> dict:
        return latest_run() or {"status": "never_run", "message": "No pipeline run has been recorded."}

    @app.post("/api/refresh")
    def refresh() -> dict:
        return run_materialization()

    return app


app = create_app()
