# Underwriting API (ChangeGenie demo app)

A small, synthetic underwriting service for demonstrating ChangeGenie. It is not a real product, and it holds no real data.

The [Loan Portal](https://github.com/ChangeGenie2026/demo-loan-portal) sends each application here to be scored. The service keeps the applicant and the assessment, and answers approve, refer or decline.

It knows applicants by `applicant_id`. The loan portal calls the same person `applicant`.

## What's here

| Part | Where |
|---|---|
| Routes | `underwriting_api/main.py`: `POST /score`, `GET /applicants/{applicant_id}`, `GET /health` |
| Scoring rule | `underwriting_api/scoring.py`: `score_application()`, an affordability check |
| Data access | `underwriting_api/db.py` |
| Schema (SQL migrations, applied in order) | `migrations/001_create_applicants.sql`, `migrations/002_create_assessments.sql`: tables `applicants` (`applicant_id`) and `assessments` |

## Run it

```powershell
python -m pip install -r requirements-dev.txt
uvicorn underwriting_api.main:app --port 8001
```

Settings:

- `UNDERWRITING_DB`: the SQLite file, default `underwriting.db`.

Migrations run when the service starts.

## Tests

```powershell
pytest
```

The tests need at least 90% coverage. CI also runs ruff and mypy.

## Rules for changes

- Changes come through pull requests.
- ChangeGenie may only push to `genie/*` branches, which a repository ruleset enforces. Its pull requests are drafts.
- A person reviews and merges them.
