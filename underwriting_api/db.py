"""Storage on SQLite. The schema comes from the SQL files in migrations/, applied in order."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parent.parent / "migrations"


@dataclass(frozen=True)
class Applicant:
    """An applicant as stored."""

    applicant_id: str
    full_name: str
    annual_income_cents: int


def connect(path: str) -> sqlite3.Connection:
    """Open the database and apply any migrations it hasn't had yet."""
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)")
    done = {row[0] for row in conn.execute("SELECT name FROM schema_migrations")}
    for script in sorted(MIGRATIONS.glob("*.sql")):
        if script.name not in done:
            conn.executescript(script.read_text(encoding="utf-8"))
            conn.execute("INSERT INTO schema_migrations (name) VALUES (?)", (script.name,))
    conn.commit()
    return conn


def upsert_applicant(conn: sqlite3.Connection, applicant: Applicant) -> None:
    """Add an applicant, or update their name and income."""
    conn.execute(
        "INSERT INTO applicants (applicant_id, full_name, annual_income_cents) VALUES (?, ?, ?) "
        "ON CONFLICT (applicant_id) DO UPDATE SET full_name = excluded.full_name, "
        "annual_income_cents = excluded.annual_income_cents",
        (applicant.applicant_id, applicant.full_name, applicant.annual_income_cents),
    )


def record_assessment(
    conn: sqlite3.Connection,
    applicant_id: str,
    amount_cents: int,
    term_months: int,
    score: int,
    decision: str,
) -> int:
    """Store one assessment and return its ID."""
    cursor = conn.execute(
        "INSERT INTO assessments (applicant_id, amount_cents, term_months, score, decision) "
        "VALUES (?, ?, ?, ?, ?)",
        (applicant_id, amount_cents, term_months, score, decision),
    )
    conn.commit()
    return int(cursor.lastrowid or 0)


def get_applicant(conn: sqlite3.Connection, applicant_id: str) -> Applicant | None:
    """An applicant by ID, or None."""
    row = conn.execute(
        "SELECT applicant_id, full_name, annual_income_cents FROM applicants "
        "WHERE applicant_id = ?",
        (applicant_id,),
    ).fetchone()
    return None if row is None else Applicant(row[0], row[1], row[2])
