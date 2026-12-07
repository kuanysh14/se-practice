
from dataclasses import dataclass
import re
from typing import Optional, Tuple

ASCII_INT_RE = re.compile(r"^-?[0-9]+$")
MAX_ITEM_ID_LEN = 32


@dataclass(frozen=True)
class LoanRequest:
    item_id: str
    quantity: int
    loan_days: int
    active_loans: int
    borrower_note: str = ""


def _parse_strict_int(raw: object) -> Optional[int]:
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        return raw
    if isinstance(raw, str):
        text = raw.strip()
        if not ASCII_INT_RE.match(text):
            return None
        return int(text)
    return None


def validate_request(
    item_id: object,
    quantity: object,
    loan_days: object,
    active_loans: object,
    borrower_note: object = "",
) -> Tuple[Optional[LoanRequest], Optional[str]]:
    if not isinstance(item_id, str) or not item_id.strip() or len(item_id.strip()) > MAX_ITEM_ID_LEN:
        return None, "item_id is required (max 32 characters)"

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
