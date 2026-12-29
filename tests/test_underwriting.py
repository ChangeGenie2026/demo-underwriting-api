"""Tests for the underwriting API."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from underwriting_api import db
from underwriting_api.main import app
from underwriting_api.scoring import monthly_payment_cents, score_application

REQUEST = {
    "applicant_id": "APP-1",
    "full_name": "Jordan Example",
    "annual_income_cents": 6_000_000,
    "amount_cents": 1_200_000,
    "term_months": 60,
}


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("UNDERWRITING_DB", str(tmp_path / "test.db"))
    return TestClient(app)


@pytest.mark.parametrize(
    ("income", "amount", "term", "decision"),
    [
        (6_000_000, 1_200_000, 60, "approve"),
        (3_000_000, 1_200_000, 24, "refer"),
        (1_200_000, 2_400_000, 12, "decline"),
        (0, 100_000, 12, "decline"),
    ],
)
def test_score_application(income: int, amount: int, term: int, decision: str) -> None:
    assessment = score_application(income, amount, term)
    assert assessment.decision == decision
    assert 0 <= assessment.score <= 100


def test_score_application_rejects_bad_input() -> None:
    with pytest.raises(ValueError):
        score_application(-1, 100, 12)
    with pytest.raises(ValueError):
        score_application(100, 0, 12)
    with pytest.raises(ValueError):
        monthly_payment_cents(100, 0)


def test_score_endpoint_stores_applicant(client: TestClient) -> None:
    response = client.post("/score", json=REQUEST)
    assert response.status_code == 200
    body = response.json()
    assert (body["applicant_id"], body["decision"], body["assessment_id"]) == (
        "APP-1",
        "approve",
        1,
    )
    applicant = client.get("/applicants/APP-1").json()
    assert applicant["full_name"] == "Jordan Example"


def test_rescoring_updates_the_applicant(client: TestClient) -> None:
    client.post("/score", json=REQUEST)
    client.post("/score", json={**REQUEST, "full_name": "Jordan Renamed"})
    assert client.get("/applicants/APP-1").json()["full_name"] == "Jordan Renamed"


@pytest.mark.parametrize(
    "change",
    [{"applicant_id": "bad"}, {"term_months": 2}, {"amount_cents": 0}, {"full_name": ""}],
)
def test_score_validates_input(client: TestClient, change: dict[str, object]) -> None:
    assert client.post("/score", json={**REQUEST, **change}).status_code == 422


def test_unknown_applicant_and_health(client: TestClient) -> None:
    assert client.get("/applicants/APP-404").status_code == 404
    assert client.get("/health").json() == {"status": "ok"}


def test_migrations_run_once(tmp_path: Path) -> None:
    path = str(tmp_path / "m.db")
    db.connect(path).close()
    conn = db.connect(path)
    names = [r[0] for r in conn.execute("SELECT name FROM schema_migrations ORDER BY name")]
    # Compared with the folder, so that a change may add a migration without breaking this test.
    assert names == sorted(script.name for script in db.MIGRATIONS.glob("*.sql"))
    assert names[:2] == ["001_create_applicants.sql", "002_create_assessments.sql"]
    conn.close()
