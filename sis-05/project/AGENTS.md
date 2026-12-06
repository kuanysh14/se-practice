# AGENTS.md — Campus Expense Splitter

## Purpose
Campus Expense Splitter is a small Python 3 standard-library utility that splits shared student project and study-group expenses across participants using `equal`, `exact`, or `weighted` modes.

## Architecture
- `splitter.py` — Pure domain logic: weight parsing, input validation, `SplitStrategy` implementations (`EqualSplitStrategy`, `ExactSplitStrategy`, `WeightedSplitStrategy`), `STRATEGIES` registry, and `split_expense()`.
- `cli.py` — Thin command-line entry point using `argparse` and `json`; delegates all calculation to `splitter.py`.
- `tests/test_splitter.py` — Unit tests using Python's built-in `unittest` module.

## Setup
Requires Python 3.10+ with standard library only. No virtual environment or third-party package installation is needed. Run commands from `sis-05/project/`.

## Safe commands
- Run all unit tests: `python -m unittest discover -s tests -v`
- Run syntax check: `python -m py_compile splitter.py cli.py tests/test_splitter.py`
- Run CLI smoke test: `python cli.py --total 120 --participants Ali,Dana,Timur --mode equal`

## Coding conventions
- Keep `splitter.py` pure and free of CLI I/O, network calls, or filesystem writes.
- Use explicit type annotations from `typing` and raise `ValueError` with clear messages on invalid inputs.
- Never use `eval()`, `exec()`, or dynamic code execution on user-supplied strings.
- Keep each splitting mode isolated in its own `SplitStrategy` class registered in `STRATEGIES`.

## Test expectations
- Every bug fix or risk mitigation must add a regression test in `tests/test_splitter.py` that fails before the fix and passes after it.
- All unit tests in `tests/test_splitter.py` and `py_compile` must pass before committing any change.
- Do not modify existing passing tests to mask a broken behavior.

## Forbidden actions
- Do not commit, print, or hardcode secrets, credentials, API keys, tokens, passwords, or `.env` files.
- Do not run production deployments, publish packages, or release artifacts from this repository.
- Do not run destructive commands such as `rm -rf`, `git push --force`, `git reset --hard`, or file deletion outside the task scope.
- Do not add, upgrade, or remove dependencies or run `pip install` without explicit human review and approval.
