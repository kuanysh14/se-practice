"""Input validation for Campus Equipment Loan Checker."""

from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class LoanRequest:
    item_id: str
    quantity: int
    loan_days: int
    active_loans: int
    borrower_note: str = ""


def _parse_strict_int(raw: object) -> Optional[int]:
    """Parse an integer value without accepting floats or booleans."""
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        return raw
    if isinstance(raw, str):
        text = raw.strip()
        if not text:
            return None
        try:
            return int(text)
        except ValueError:
            return None
    return None


def validate_request(
    item_id: object,
    quantity: object,
    loan_days: object,
    active_loans: object,
    borrower_note: object = "",
) -> Tuple[Optional[LoanRequest], Optional[str]]:
    """Validate raw request fields and return (LoanRequest, None) or (None, error_message)."""
    if not isinstance(item_id, str) or not item_id.strip():
        return None, "item_id is required"

    qty = _parse_strict_int(quantity)
    if qty is None or not (1 <= qty <= 5):
        return None, "quantity must be an integer between 1 and 5"

    days = _parse_strict_int(loan_days)
    if days is None or not (1 <= days <= 14):
        return None, "loan_days must be an integer between 1 and 14"

    active = _parse_strict_int(active_loans)
    if active is None or not (0 <= active <= 3):
        return None, "active_loans must be an integer between 0 and 3"

    note = "" if borrower_note is None else str(borrower_note).strip()
    if len(note) > 80:
        return None, "borrower_note must be 80 characters or fewer"

    return (
        LoanRequest(
            item_id=item_id.strip().upper(),
            quantity=qty,
            loan_days=days,
            active_loans=active,
            borrower_note=note,
        ),
        None,
    )
