"""Command-line interface for Campus Expense Splitter."""

import argparse
import json
from splitter import split_expense


def main() -> None:
    parser = argparse.ArgumentParser(description="Split a shared campus expense.")
    parser.add_argument("--total", type=float, required=True, help="Total amount to split")
    parser.add_argument("--participants", required=True, help="Comma-separated names")
    parser.add_argument("--mode", default="equal", choices=["equal", "exact", "weighted"])
    parser.add_argument("--weights", default=None, help="Comma-separated weights for weighted mode")
    parser.add_argument("--exact", default=None, help="JSON object of name:amount for exact mode")
    args = parser.parse_args()

    participants = [p.strip() for p in args.participants.split(",") if p.strip()]
    exact_amounts = json.loads(args.exact) if args.exact else None

    result = split_expense(
        total=args.total,
        participants=participants,
        mode=args.mode,
        weights=args.weights,
        exact_amounts=exact_amounts,
    )
    for name, amount in result.items():
        print(f"{name}: {amount:.2f}")


if __name__ == "__main__":
    main()
