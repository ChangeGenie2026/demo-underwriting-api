"""The scoring rule: a simple affordability check on synthetic data."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Decision = Literal["approve", "refer", "decline"]
APPROVE_AT = 70
REFER_AT = 40


@dataclass(frozen=True)
class Assessment:
    """The result of scoring one application.

    Attributes:
        score: 0 (worst) to 100 (best).
        decision: approve, refer (a person decides) or decline.
    """

    score: int
    decision: Decision


def monthly_payment_cents(amount_cents: int, term_months: int) -> int:
    """The repayment per month, ignoring interest (good enough for a demo)."""
    if term_months <= 0:
        raise ValueError("term_months must be positive")
    return -(-amount_cents // term_months)


def score_application(annual_income_cents: int, amount_cents: int, term_months: int) -> Assessment:
    """Score an application by how much of the applicant's income the repayment takes.

    Args:
        annual_income_cents: The applicant's yearly income.
        amount_cents: The amount asked for.
        term_months: How many months to repay over.

    Returns:
        The score and the decision.

    Raises:
        ValueError: If an amount is negative or the term isn't positive.
    """
    if annual_income_cents < 0 or amount_cents <= 0:
        raise ValueError("income must be zero or more and the amount positive")
    payment = monthly_payment_cents(amount_cents, term_months)
    monthly_income = annual_income_cents / 12
    if monthly_income == 0:
        return Assessment(0, "decline")
    share = payment / monthly_income
    score = max(0, min(100, round(100 - share * 200)))
    if score >= APPROVE_AT:
        return Assessment(score, "approve")
    if score >= REFER_AT:
        return Assessment(score, "refer")
    return Assessment(score, "decline")
