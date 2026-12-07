"""Core eligibility logic for Campus Equipment Loan Checker."""

from dataclasses import dataclass
from typing import Dict, Optional
from validate import validate_request

CATALOG: Dict[str, Dict[str, object]] = {
    "CAM-01": {"name": "Canon DSLR Kit", "stock": 2},
    "PROJ-02": {"name": "Portable Projector", "stock": 1},
    "MIC-03": {"name": "USB Condenser Mic", "stock": 0},
}

MAX_ACTIVE_LOANS = 2


@dataclass(frozen=True)
class LoanDecision:
    status: str
    reason_code: str
    message: str
    remaining_stock: Optional[int] = None
    due_in_days: Optional[int] = None


def check_loan(
    item_id: object,
    quantity: object,
    loan_days: object,
    active_loans: object,
    borrower_note: object = "",
) -> LoanDecision:
    """Evaluate a loan request against catalog stock and borrower limits."""
    req, err = validate_request(item_id, quantity, loan_days, active_loans, borrower_note)
    if err or req is None:
        return LoanDecision("REJECTED", "INVALID_INPUT", err or "Invalid input")

    item = CATALOG.get(req.item_id)
    if item is None:
        return LoanDecision("REJECTED", "UNKNOWN_ITEM", f"Unknown item ID: {req.item_id}")

    if req.active_loans >= MAX_ACTIVE_LOANS:
        return LoanDecision(
            "REJECTED",
            "LOAN_LIMIT_REACHED",
            f"Borrower already has {req.active_loans} active loans (max {MAX_ACTIVE_LOANS}).",
        )

    stock = int(item["stock"])
    if stock == 0:
        return LoanDecision("REJECTED", "OUT_OF_STOCK", f"{req.item_id} is currently out of stock.")

    if req.quantity > stock:
        return LoanDecision(
            "REJECTED",
            "EXCEEDS_STOCK",
            f"Requested {req.quantity}, but only {stock} unit(s) of {req.item_id} available.",
        )

    remaining = stock - req.quantity
    return LoanDecision(
        status="APPROVED",
        reason_code="OK",
        message=f"Approved {req.quantity}x {item['name']} ({req.item_id}) for {req.loan_days} day(s).",
        remaining_stock=remaining,
        due_in_days=req.loan_days,
    )
