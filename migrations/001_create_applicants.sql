-- Applicants known to underwriting. applicant_id is the loan portal's reference.
CREATE TABLE applicants (
  applicant_id TEXT PRIMARY KEY,
  full_name TEXT NOT NULL,
  annual_income_cents INTEGER NOT NULL CHECK (annual_income_cents >= 0),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
