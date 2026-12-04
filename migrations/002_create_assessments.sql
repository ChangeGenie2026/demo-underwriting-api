-- One row per scoring request.
CREATE TABLE assessments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  applicant_id TEXT NOT NULL REFERENCES applicants (applicant_id),
  amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
  term_months INTEGER NOT NULL CHECK (term_months BETWEEN 6 AND 360),
  score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
  decision TEXT NOT NULL CHECK (decision IN ('approve', 'refer', 'decline')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX assessments_applicant ON assessments (applicant_id);
