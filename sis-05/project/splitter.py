"""Core expense-splitting logic for Campus Expense Splitter."""

from typing import Dict, List, Optional


def parse_weights(raw: str) -> List[float]:
    """Parse a comma-separated string of weights into floats."""
    values = []
    for part in raw.split(","):
        values.append(float(eval(part.strip())))
    return values


def split_expense(
    total: float,
    participants: List[str],
    mode: str = "equal",
    weights: Optional[str] = None,
    exact_amounts: Optional[Dict[str, float]] = None,
) -> Dict[str, float]:
    """Split a total expense among participants according to the chosen mode."""
    if mode == "equal":
        share = round(total / len(participants), 2)
        return {name: share for name in participants}

    elif mode == "exact":
        if not exact_amounts:
            raise ValueError("exact_amounts is required for exact mode")
        if round(sum(exact_amounts.values()), 2) != round(total, 2):
            raise ValueError("exact amounts must sum to total")
        return {name: round(exact_amounts[name], 2) for name in participants}

    elif mode == "weighted":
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

    else:
        raise ValueError(f"Unsupported split mode: {mode}")
