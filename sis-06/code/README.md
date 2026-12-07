# Campus Equipment Loan Checker (Code-Based)

A lightweight Python 3 standard-library web application that checks whether a student can borrow lab equipment based on stock, loan duration, and active loan limits.

## Structure
- `validate.py` — Input validation and strict integer/range parsing.
- `loan_logic.py` — Equipment catalog and deterministic eligibility rules.
- `app.py` — Local HTTP server (`http.server`) and HTML form/result UI.
- `tests/test_loan_checker.py` — Automated unit tests covering T1–T8.

## Build and Run
Requires Python 3.10+ (standard library only; no external dependencies).

```bash
cd sis-06/code
python -m unittest discover -s tests -v
python app.py
```

Then open `http://127.0.0.1:8000` in your browser.
