"""HTTP API of the underwriting service.

Run:  uvicorn underwriting_api.main:app --port 8001
Settings: UNDERWRITING_DB (SQLite path, default ./underwriting.db).
"""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from . import db
from .scoring import Decision, score_application

app = FastAPI(title="Underwriting API", version="1.0.0")


class ScoreRequest(BaseModel):
    """What the loan portal sends to have an application scored."""

    applicant_id: Annotated[str, Field(pattern=r"^APP-[0-9]{1,9}$")]
    full_name: Annotated[str, Field(min_length=1, max_length=200)]
    annual_income_cents: Annotated[int, Field(ge=0, le=10**12)]
    amount_cents: Annotated[int, Field(gt=0, le=10**11)]
    term_months: Annotated[int, Field(ge=6, le=360)]


class ScoreResponse(BaseModel):
    """The underwriting result."""

    assessment_id: int
    applicant_id: str
    score: int
    decision: Decision


class ApplicantResponse(BaseModel):
    """An applicant as underwriting knows them."""

    applicant_id: str
    full_name: str
    annual_income_cents: int


def database() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency: a connection for this request."""
    conn = db.connect(os.environ.get("UNDERWRITING_DB", "underwriting.db"))
    try:
        yield conn
    finally:
        conn.close()


Database = Annotated[sqlite3.Connection, Depends(database)]


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check."""
    return {"status": "ok"}


@app.post("/score")
def score(request: ScoreRequest, conn: Database) -> ScoreResponse:
    """Score an application and keep the applicant and the assessment."""
    db.upsert_applicant(
        conn, db.Applicant(request.applicant_id, request.full_name, request.annual_income_cents)
    )
    result = score_application(
        request.annual_income_cents, request.amount_cents, request.term_months
    )
    assessment_id = db.record_assessment(
        conn,
        request.applicant_id,
        request.amount_cents,
        request.term_months,
        result.score,
        result.decision,
    )
    return ScoreResponse(
        assessment_id=assessment_id,
        applicant_id=request.applicant_id,
        score=result.score,
        decision=result.decision,
    )


@app.get("/applicants/{applicant_id}")
def get_applicant(applicant_id: str, conn: Database) -> ApplicantResponse:
    """An applicant by ID."""
    applicant = db.get_applicant(conn, applicant_id)
    if applicant is None:
        raise HTTPException(404, "No such applicant.")
    return ApplicantResponse(
        applicant_id=applicant.applicant_id,
        full_name=applicant.full_name,
        annual_income_cents=applicant.annual_income_cents,
    )
