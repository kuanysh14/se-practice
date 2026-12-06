# Campus Expense Splitter

A lightweight Python 3 utility for splitting shared student project or study-group expenses across participants.

## Supported Modes
- `equal`: divides the total evenly across all participants.
- `exact`: assigns explicit per-person amounts that must sum to the total.
- `weighted`: divides the total proportionally using comma-separated numeric weights.

## Requirements
- Python 3.10+ (standard library only; no external dependencies).

## Usage
```bash
python cli.py --total 120 --participants Ali,Dana,Timur --mode equal
python cli.py --total 100 --participants Ali,Dana --mode weighted --weights "3,1"
```

## Running Tests
```bash
python -m unittest discover -s tests -v
```
