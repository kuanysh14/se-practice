"""Core expense-splitting logic for Campus Expense Splitter."""

from abc import ABC, abstractmethod
import math
from typing import Dict, List, Optional


def parse_weights(raw: str) -> List[float]:
    """Parse a comma-separated string of positive finite numeric weights."""
    values: List[float] = []
    for part in raw.split(","):
        token = part.strip()
        if not token:
            raise ValueError("weight entries must not be empty")
        try:
            value = float(token)
        except ValueError as exc:
            raise ValueError(f"invalid numeric weight: {token!r}") from exc
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"weights must be finite positive numbers: {token!r}")
        values.append(value)
    return values


class SplitStrategy(ABC):
    """Strategy interface for splitting an expense across participants."""

    @abstractmethod
    def split(
        self,
        total: float,
        participants: List[str],
        weights: Optional[str] = None,
        exact_amounts: Optional[Dict[str, float]] = None,
    ) -> Dict[str, float]:
        """Compute each participant's share."""


class EqualSplitStrategy(SplitStrategy):
    def split(
        self,
        total: float,
        participants: List[str],
        weights: Optional[str] = None,
        exact_amounts: Optional[Dict[str, float]] = None,
    ) -> Dict[str, float]:
        share = round(total / len(participants), 2)
        return {name: share for name in participants}


class ExactSplitStrategy(SplitStrategy):
    def split(
        self,
        total: float,
        participants: List[str],
        weights: Optional[str] = None,
        exact_amounts: Optional[Dict[str, float]] = None,
    ) -> Dict[str, float]:
        if not exact_amounts:
            raise ValueError("exact_amounts is required for exact mode")
        if round(sum(exact_amounts.values()), 2) != round(total, 2):
            raise ValueError("exact amounts must sum to total")
        return {name: round(exact_amounts[name], 2) for name in participants}


class WeightedSplitStrategy(SplitStrategy):
    def split(
        self,
        total: float,
        participants: List[str],
        weights: Optional[str] = None,
        exact_amounts: Optional[Dict[str, float]] = None,
    ) -> Dict[str, float]:
        if not weights:
            raise ValueError("weights are required for weighted mode")
        parsed = parse_weights(weights)
        if len(parsed) != len(participants):
            raise ValueError("weights count must match participants count")
        weight_sum = sum(parsed)
        return {
            name: round(total * (w / weight_sum), 2)
            for name, w in zip(participants, parsed)
        }


STRATEGIES: Dict[str, SplitStrategy] = {
    "equal": EqualSplitStrategy(),
    "exact": ExactSplitStrategy(),
    "weighted": WeightedSplitStrategy(),
}


def _validate_inputs(total: float, participants: List[str]) -> None:
    """Validate total amount and participant list before dispatching."""
    if not isinstance(total, (int, float)) or isinstance(total, bool) or not math.isfinite(total) or total <= 0:
        raise ValueError("total must be a finite positive number")
    if not participants:
        raise ValueError("participants list must not be empty")
    cleaned = [name.strip() for name in participants]
    if any(not name for name in cleaned):
        raise ValueError("participant names must not be blank")
    if len(set(cleaned)) != len(cleaned):
        raise ValueError("participant names must be unique")


def split_expense(
    total: float,
    participants: List[str],
    mode: str = "equal",
    weights: Optional[str] = None,
    exact_amounts: Optional[Dict[str, float]] = None,
) -> Dict[str, float]:
    """Validate inputs and split a total expense among participants."""
    _validate_inputs(total, participants)
    strategy = STRATEGIES.get(mode)
    if strategy is None:
        raise ValueError(f"Unsupported split mode: {mode}")
    return strategy.split(
        total=total,
        participants=participants,
        weights=weights,
        exact_amounts=exact_amounts,
    )
