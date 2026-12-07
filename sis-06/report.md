# SIS #06 — Report

**Name:** Olzhabay Kuanysh
**Group:** Monday 18:00-19:00
**Date:** 2026-12-07

Fill in every section. **Do not delete, rename or renumber the headings.** The checker and the
grader find your answers by them. You can add rows to any table, but never remove its header.

---

## 1. Setup

| |  |
| --- |---|
| Application (name, and what it does in one line) | Campus Equipment Loan Checker, checks whether a student can borrow lab equipment based on stock, loan duration, and active loan limits. |
| The feature (one line) | Stateless loan eligibility and remaining-stock/due-days checker across a fixed 3-item lab catalog. |
| Starting version (`new`, or the commit hash of the unchanged starting version) | new |
| Code-based stack (language, framework) | Python 3.13 (standard library only: `http.server`, `urllib.parse`, `html`, `re`, `dataclasses`, `unittest`) |
| Low-code platform and plan | Google Sheets, Free personal plan (exported as `lowcode/campus-loan-checker.xlsx`) |
| Assistant (tool) | Claude for read-only code review; Gemini (web) for scaffolding and verification |
| Exact model (with its version, or `not displayed`) | Claude Sonnet 5.5; Gemini 4 Neon |
| Environment (OS, browser, editor, runtime versions) | Windows 11, PowerShell, Chrome, PyCharm, Python 3.13 |

---

## 2. Task 1 — baseline and requirements

### 2.1 User, problem, feature and scope


Student lab coordinators and club members frequently lend shared equipment such as cameras, projectors, and microphones for short coursework demos. Without a consistent eligibility check, borrowers request unavailable items, exceed the two-loan cap, or enter invalid durations that cause manual back-and-forth before checkout.

Campus Equipment Loan Checker solves this by providing a single deterministic feature: **Loan Eligibility & Return-Window Evaluation**. Given an equipment `item_id`, requested `quantity`, `loan_days`, borrower `active_loans`, and an optional short `borrower_note`, the feature validates all fields, checks the fixed three-item lab catalog (`CAM-01`, `PROJ-02`, `MIC-03`), enforces the two-loan limit and available stock, and immediately returns either `APPROVED` (with `remaining_stock` and `due_in_days`) or `REJECTED` with a specific reason code.

In scope are input validation, deterministic rule evaluation in a fixed priority order, clear user-facing feedback, and identical behavior across both the code-based web app and the Google Sheets workbook. Out of scope are persistent database storage, stock reservation mutations, user authentication, payment handling, email notifications, and real student records. Only fictional catalog data is used.

### 2.2 Acceptance criteria

Four to six, AC1–AC6. **Kind:** `normal`, `invalid input` or `failure`. At least one `invalid input`
and one `failure`.

| ID | Observable criterion | Kind | How I check it |
| --- | --- | --- | --- |
| AC1 | A valid request within stock and loan limits returns `APPROVED` with `remaining_stock = stock - quantity` and `due_in_days = loan_days`. | normal | Run `T1` and `T2` in `unittest` (`test_loan_checker.py`) and Google Sheets `Test_Suite` tab. |
| AC2 | A borrower with `active_loans >= 2` is rejected with `REJECTED (LOAN_LIMIT_REACHED)`. | normal | Run `T3` in `unittest` and Google Sheets `Test_Suite` tab. |
| AC3 | Non-integer quantities (e.g., `2.5`) or out-of-range values (`quantity=0`, `loan_days=20`, `active_loans=-1`) return `REJECTED (INVALID_INPUT)`. | invalid input | Run `T4` and `T5` in `unittest` and Google Sheets `Test_Suite` tab. |
| AC4 | Requesting an out-of-stock item (`MIC-03`) or unknown item (`UNKNOWN-99`) returns `REJECTED (OUT_OF_STOCK)` or `REJECTED (UNKNOWN_ITEM)` without crashing. | failure | Run `T6` and `T7` in `unittest` and Google Sheets `Test_Suite` tab. |
| AC5 | Repeating the same valid request produces the exact same `APPROVED` output without mutating catalog stock. | normal | Run `T8` in `unittest` and Google Sheets `Test_Suite` tab. |

### 2.3 Feature contract

| Part | Specification |
| --- | --- |
| Inputs (types, allowed ranges) | `item_id`: non-empty string (max 32 chars, trimmed and uppercased); `quantity`: strict integer `1..5`; `loan_days`: strict integer `1..14`; `active_loans`: strict integer `0..3`; `borrower_note`: optional string `<= 80` chars. |
| Outputs | `status` (`APPROVED` or `REJECTED`), `reason_code` (`OK`, `INVALID_INPUT`, `UNKNOWN_ITEM`, `LOAN_LIMIT_REACHED`, `OUT_OF_STOCK`, `EXCEEDS_STOCK`), human-readable message, plus `remaining_stock` and `due_in_days` when `APPROVED`. |
| Rules | Checked in exact order: (1) validate types/ranges (`INVALID_INPUT`), (2) lookup `item_id` in catalog (`UNKNOWN_ITEM`), (3) reject if `active_loans >= 2` (`LOAN_LIMIT_REACHED`), (4) reject if `stock == 0` (`OUT_OF_STOCK`), (5) reject if `quantity > stock` (`EXCEEDS_STOCK`), (6) approve with `remaining_stock = stock - quantity` and `due_in_days = loan_days`. |
| Error feedback | Never crashes or shows a stack trace for bad domain inputs; returns `REJECTED` with the exact machine-readable `reason_code` and clear explanation. |

Example data, at least three rows:

| # | Input | Expected result |
| --- | --- | --- |
| 1 | `item_id=CAM-01, quantity=1, loan_days=7, active_loans=0` | `APPROVED (OK)`, `remaining_stock=1`, `due_in_days=7` |
| 2 | `item_id=CAM-01, quantity=2.5, loan_days=3, active_loans=0` | `REJECTED (INVALID_INPUT)` |
| 3 | `item_id=MIC-03, quantity=1, loan_days=5, active_loans=0` | `REJECTED (OUT_OF_STOCK)` |

---

## 3. Task 2 — code-based implementation

### 3.1 Structure

The file in `code/` for each part (add the function name if you like: `code/logic.js: decide`).

| Part | File in `code/` | What it does |
| --- | --- | --- |
| Input validation | `code/validate.py: validate_request` | Parses strict ASCII integers (`_parse_strict_int`), enforces numeric ranges and string length caps (`item_id <= 32`, `borrower_note <= 80`), and returns `(LoanRequest, None)` or `(None, error)`. |
| Core logic | `code/loan_logic.py: check_loan` | Holds the 3-item `CATALOG`, enforces `MAX_ACTIVE_LOANS = 2`, stock availability, and returns an immutable `LoanDecision`. |
| User-facing output | `code/app.py: render_page` | Serves a local `http.server` HTML form on `127.0.0.1:8000`, parses POST fields, HTML-escapes all dynamic values with `html.escape()`, and displays the decision banner. |

### 3.2 Build and run

The commands, exactly as in `code/README.md`:

```text
cd sis-06/code
python -m unittest discover -s tests -v
python app.py
```

### 3.3 Demonstration

`evidence/code-app.png` shows the running Python web app at `http://127.0.0.1:8000` with the 3-item catalog table, the submitted `CAM-01` (`quantity=1`, `loan_days=7`, `active_loans=0`) form, and the green `APPROVED (OK)` banner displaying `Remaining stock: 1 | Due in: 7 day(s)`.

### 3.4 AI prompts, edits and my own decisions

**Kind:** `prompt` (what you asked), `edit` (a substantive change to the AI's output) or `decision`
(a choice you made yourself). At least three rows, at least one `prompt` and one `decision`.

| # | Kind | What | Why |
| --- | --- | --- | --- |
| 1 | decision | Chose pure Python 3 standard library (`http.server` + `unittest`) instead of React/Node. | Eliminates third-party dependency risk (0 npm packages) and guarantees instant local execution from a clean checkout. |
| 2 | prompt | Asked Gemini (`Gemini 4 Neon`) to scaffold `validate.py`, `loan_logic.py`, `app.py`, and `tests/test_loan_checker.py` implementing T1–T8 with strict separation of validation, logic, and UI. | Keeps each concern in its own file as required by §3.1 and lets `unittest` verify domain logic independently of HTTP. |
| 3 | edit | Added `html.escape(..., quote=True)` across every interpolated field in `code/app.py` and replaced `int(text)` with `ASCII_INT_RE` plus a 32-char `item_id` cap in `code/validate.py` after Claude's review. | Closed the confirmed reflected XSS sink (Finding #1) and strict-integer bypasses (`+1`, `0_1`, fullwidth digits — Finding #5). |

---

## 4. Task 3 — low-code implementation

### 4.1 Platform

| | |
| --- | --- |
| Platform | Google Sheets |
| Plan (`free` and its name) | Free personal Google account (Google Sheets web) |
| Built-in AI used? (`no` / `yes`: what it generated) | no |
| Export in `lowcode/` (the file names, or `none`: see `lowcode/README.md`) | `lowcode/campus-loan-checker.xlsx` |

### 4.2 Configuration

How each part of the contract (§2.3) is configured in the builder.

| Part | How I configured it |
| --- | --- |
| Inputs | Yellow input cells on the `Checker` tab (`B10:B14`: Item ID, Quantity, Loan Days, Active Loans, Borrower Note) and parallel columns `C2:G9` on the `Test_Suite` tab. |
| Rules | Nested `IF()` formula in `Checker!B18` (and `Test_Suite!I2:I9`) checking validation first (`INVALID_INPUT`), then `COUNTIF` for `UNKNOWN_ITEM`, `>=2` for `LOAN_LIMIT_REACHED`, `INDEX/MATCH` stock `=0` for `OUT_OF_STOCK`, and `>` stock for `EXCEEDS_STOCK`. |
| Outputs | Green decision cells `Checker!B17:B20` (`Status`, `Reason Code`, `Remaining Stock`, `Due In Days`) and `Test_Suite!H2:K9` updating automatically on input change. |
| Sample data | Fixed 3-row Equipment Catalog table in `Checker!A5:C7` (`CAM-01` stock 2, `PROJ-02` stock 1, `MIC-03` stock 0) and 8 pre-populated test rows `T1–T8` in `Test_Suite!A2:G9`. |
| Expressions | Standard spreadsheet formulas only (`IF`, `OR`, `AND`, `ISNUMBER`, `INT`, `TRIM`, `UPPER`, `LEN`, `COUNTIF`, `INDEX`, `MATCH`) so they work identically in Google Sheets and Excel. |

### 4.3 Restrictions and workarounds

| Restriction | Workaround |
| --- | --- |
| Google Sheets has no native server-side HTTP API or automated unit-test runner. | Created a dedicated `Test_Suite` tab (`T1–T8`) running the identical formula across all 8 cases simultaneously and captured `evidence/lowcode-tests.png`. |
| Spreadsheet locale formatting displays decimals with a comma (`2,5`) in regional locales and allows editors to overwrite formulas accidentally. | Used `ISNUMBER()` + `INT(x)<>x` so decimal numbers are rejected regardless of locale display, and documented formula-protection trade-offs in §7–§8. |

### 4.4 Incomplete, mocked or simulated

None, all 8 test cases (`T1–T8`) were evaluated live by real Google Sheets formulas (`evidence/lowcode-sheets.png` and `evidence/lowcode-tests.png`) with zero mocked or hand-typed results.

---

## 5. Task 4 — common test suite

At least eight cases, T1–T8, written **before** either version was built. **Category:** `normal`,
`boundary`, `invalid`, `repeated`, `error`, every one at least once. **Verdict:** `PASS`, `FAIL`,
`SIMULATED` or `NOT RUN`. A simulated result is never `PASS`.

| ID | Category | Input | Expected | Code-based observed | Code verdict | Low-code observed | Low-code verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T1 | normal | `CAM-01, qty=1, days=7, active=0` | `APPROVED (OK), rem=1, due=7` | `APPROVED (OK), rem=1, due=7` | PASS | `APPROVED, OK, 1, 7` | PASS |
| T2 | boundary | `PROJ-02, qty=1, days=14, active=1` | `APPROVED (OK), rem=0, due=14` | `APPROVED (OK), rem=0, due=14` | PASS | `APPROVED, OK, 0, 14` | PASS |
| T3 | boundary | `CAM-01, qty=1, days=3, active=2` | `REJECTED (LOAN_LIMIT_REACHED)` | `REJECTED (LOAN_LIMIT_REACHED)` | PASS | `REJECTED, LOAN_LIMIT_REACHED, -, -` | PASS |
| T4 | invalid | `CAM-01, qty=2.5, days=3, active=0` | `REJECTED (INVALID_INPUT)` | `REJECTED (INVALID_INPUT)` | PASS | `REJECTED, INVALID_INPUT, -, -` | PASS |
| T5 | invalid | `CAM-01, qty=0, days=20, active=-1` | `REJECTED (INVALID_INPUT)` | `REJECTED (INVALID_INPUT)` | PASS | `REJECTED, INVALID_INPUT, -, -` | PASS |
| T6 | error | `MIC-03, qty=1, days=5, active=0` | `REJECTED (OUT_OF_STOCK)` | `REJECTED (OUT_OF_STOCK)` | PASS | `REJECTED, OUT_OF_STOCK, -, -` | PASS |
| T7 | error | `UNKNOWN-99, qty=1, days=5, active=0` | `REJECTED (UNKNOWN_ITEM)` | `REJECTED (UNKNOWN_ITEM)` | PASS | `REJECTED, UNKNOWN_ITEM, -, -` | PASS |
| T8 | repeated | `CAM-01, qty=1, days=7, active=0` (run twice) | Identical `APPROVED (OK), rem=1, due=7` | Both calls returned `APPROVED (OK), rem=1, due=7` | PASS | Row T8 matches T1: `APPROVED, OK, 1, 7` | PASS |

---

## 6. Task 5 — agentic code review

### 6.1 The review

How you made sure the assistant made no automatic changes, and what it was given:

I ran the review in a fresh Claude web chat session with zero filesystem, terminal, or Git access, and explicitly instructed the assistant in the prompt not to edit, rewrite, or generate replacement files. I pasted `code/validate.py`, `code/loan_logic.py`, `code/app.py`, and a summary of `code/tests/test_loan_checker.py`, and verified with `git status` afterwards that zero files were modified.

What you sent, exactly:

```text
Perform a strictly read-only code review of the Python application below. Do NOT edit, rewrite, or generate replacement files — only analyze and report findings in plain text.

Review all five areas: correctness, security, maintainability, testing, and failure handling. List 6 to 8 numbered findings. For each finding, state the area, the exact file and function/line, a concrete trigger or exploit, and whether it is directly observable from the code shown.

=== code/validate.py ===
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

def validate_request(item_id, quantity, loan_days, active_loans, borrower_note="") -> Tuple[Optional[LoanRequest], Optional[str]]:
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
    return LoanRequest(item_id=item_id.strip().upper(), quantity=qty, loan_days=days, active_loans=active, borrower_note=note), None

=== code/loan_logic.py ===
from dataclasses import dataclass
from typing import Dict, Optional
from validate import validate_request

CATALOG = {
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

def check_loan(item_id, quantity, loan_days, active_loans, borrower_note="") -> LoanDecision:
    req, err = validate_request(item_id, quantity, loan_days, active_loans, borrower_note)
    if err or req is None:
        return LoanDecision("REJECTED", "INVALID_INPUT", err or "Invalid input")
    item = CATALOG.get(req.item_id)
    if item is None:
        return LoanDecision("REJECTED", "UNKNOWN_ITEM", f"Unknown item ID: {req.item_id}")
    if req.active_loans >= MAX_ACTIVE_LOANS:
        return LoanDecision("REJECTED", "LOAN_LIMIT_REACHED", f"Borrower already has {req.active_loans} active loans (max {MAX_ACTIVE_LOANS}).")
    stock = int(item["stock"])
    if stock == 0:
        return LoanDecision("REJECTED", "OUT_OF_STOCK", f"{req.item_id} is currently out of stock.")
    if req.quantity > stock:
        return LoanDecision("REJECTED", "EXCEEDS_STOCK", f"Requested {req.quantity}, but only {stock} unit(s) of {req.item_id} available.")
    return LoanDecision("APPROVED", "OK", f"Approved {req.quantity}x {item['name']} ({req.item_id}) for {req.loan_days} day(s).", stock - req.quantity, req.loan_days)

=== code/app.py ===
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from loan_logic import CATALOG, check_loan

HOST = "127.0.0.1"
PORT = 8000

def render_page(form_values=None, decision=None) -> str:
    vals = form_values or {"item_id": "CAM-01", "quantity": "1", "loan_days": "7", "active_loans": "0", "borrower_note": ""}
    catalog_rows = "".join(f"<tr><td>{cid}</td><td>{info['name']}</td><td>{info['stock']}</td></tr>" for cid, info in CATALOG.items())
    result_html = ""
    if decision is not None:
        badge_color = "#15803d" if decision.status == "APPROVED" else "#b91c1c"
        note_line = f"<p><strong>Note:</strong> {vals.get('borrower_note', '')}</p>" if vals.get("borrower_note") else ""
        extra = f"<p><strong>Remaining stock:</strong> {decision.remaining_stock} | <strong>Due in:</strong> {decision.due_in_days} day(s)</p>" if decision.status == "APPROVED" else ""
        result_html = f"<div><h2>{decision.status} ({decision.reason_code})</h2><p>{decision.message}</p>{extra}{note_line}</div>"
    return f"""<!DOCTYPE html><html><body>
      <table><tbody>{catalog_rows}</tbody></table>
      <form method="POST" action="/">
        <input name="item_id" value="{vals.get('item_id', '')}">
        <input name="quantity" value="{vals.get('quantity', '')}">
        <input name="loan_days" value="{vals.get('loan_days', '')}">
        <input name="active_loans" value="{vals.get('active_loans', '')}">
        <input name="borrower_note" value="{vals.get('borrower_note', '')}">
      </form>{result_html}</body></html>"""

class LoanHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = render_page().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        parsed = parse_qs(raw, keep_blank_values=True)
        vals = {k: parsed.get(k, [""])[0] for k in ("item_id", "quantity", "loan_days", "active_loans", "borrower_note")}
        decision = check_loan(**vals)
        body = render_page(vals, decision).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

=== code/tests/test_loan_checker.py ===
8 unit tests covering T1-T8 (normal approved, boundary max days/exact stock, boundary loan limit reached, invalid decimal quantity, invalid out-of-range, error out of stock, error unknown item, repeated stateless call). No HTTP/HTML tests or XSS tests yet.
```

The answer, pasted unedited:

```text
Here's the review. I treated the HTML entities in the paste (&lt;, &#39; and so on) as paste artifacts. Taken literally, those f-strings wouldn't parse.
1. Reflected XSS in the rendered page
  - Area: Security
  - Location: code/app.py, render_page(). The five <input ... value="{vals.get(...)}"> lines and the note_line f-string are the main sinks. The UNKNOWN_ITEM message also echoes item_id, though uppercasing makes payloads harder there.
  - Trigger: POST borrower_note="><script>alert(document.domain)</script>, or put the same value in item_id. Nothing is passed through html.escape, so the payload closes the attribute and the script runs. note_line prints the raw vals value rather than the validated note, so even a note that fails the 80-character check is echoed in full. The form has no CSRF token, so any site the user visits can auto-submit it to 127.0.0.1:8000. Binding to localhost narrows the exposure but doesn't remove it.
  - Observable: Yes, directly.
2. Loan limit is enforced on client-supplied data
  - Area: Security / Correctness
  - Location: code/app.py, do_POST(), where vals is built from the form fields and includes active_loans. That value reaches code/loan_logic.py, check_loan(), at the check if req.active_loans >= MAX_ACTIVE_LOANS.
  - Trigger: A borrower who already has 2 loans submits active_loans=0 and is approved.
  - Observable: Yes, within the shown code, since there's no server-side lookup. A real loan store elsewhere isn't shown.
3. Malformed requests crash the handler or stall the server
  - Area: Failure handling
  - Location: code/app.py, do_POST(), at int(self.headers.get("Content-Length", "0")) and self.rfile.read(length).decode("utf-8").
  - Trigger:
    - Content-Length: abc raises ValueError.
    - A body containing byte 0xFF raises UnicodeDecodeError, e.g. curl --data-binary $'\xff' http://127.0.0.1:8000/.
    - Neither error is caught. The client gets a dropped connection instead of a 400, and the traceback goes to stderr.
    - Content-Length: -1, or a value larger than the body actually sent, makes read() wait indefinitely with no timeout.
    - There's no size cap, so a huge body is read fully into memory.
  - Observable: The crashes are directly observable. The "blocks everyone" impact assumes the single-threaded HTTPServer is what gets started. It's imported, but the startup code isn't shown.
4. Approval doesn't reserve stock
  - Area: Correctness
  - Location: code/loan_logic.py, check_loan(), final return ... stock - req.quantity. CATALOG is never updated.
  - Trigger: Submit two POSTs for CAM-01 with quantity 2. Both come back APPROVED with "Remaining stock: 0", while the catalog table still shows 2.
  - Observable: The behavior is directly observable. Whether it's a defect depends on the spec. T8 ("repeated stateless call") suggests statelessness is intended, and in that case the "Approved / Remaining stock" wording overstates what actually happened.
5. The "strict" integer parser is lenient
  - Area: Correctness
  - Location: code/validate.py, _parse_strict_int(), at return int(text).
  - Trigger: int() accepts +3, 0_3 (underscore digit separator), and non-ASCII digits such as ３ or ٣. All of these are accepted as 3, and the page then echoes the raw text. Separately, item_id has no length cap, so arbitrarily long values pass and are echoed twice.
  - Observable: Yes. This is standard int() behavior. The risk is low, but it contradicts the function's name.
6. Loan limit is defined in two places
  - Area: Maintainability
  - Location: code/validate.py, validate_request(), which allows 0 <= active <= 3, versus MAX_ACTIVE_LOANS = 2 in code/loan_logic.py.
  - Trigger: active_loans=3 returns LOAN_LIMIT_REACHED, but 4 returns INVALID_INPUT, so the same condition gets two reason codes. Raising MAX_ACTIVE_LOANS to 4 later would be silently capped by the validator.
  - Observable: Yes, directly.
7. Fragile imports and dead code
  - Area: Maintainability
  - Location: code/loan_logic.py (from validate import ...), code/app.py (from loan_logic import ...), plus badge_color, HTTPServer, HOST and PORT in app.py.
  - Trigger: Running pytest from the repo root, or python -m code.app, fails with ModuleNotFoundError unless code/ is on sys.path. A folder named code also collides with the stdlib code module. badge_color is computed but never used, and nothing in the shown file starts the server.
  - Observable: The imports and unused names are directly observable. Whether the tests actually break depends on path setup that isn't shown.
8. Tests skip the riskiest layer
  - Area: Testing
  - Location: code/tests/test_loan_checker.py, based on its summary.
  - Trigger: The finding 1 payload, the finding 3 requests and the active_loans=0 spoof would all pass the current suite. Boundaries that aren't pinned:
    - note length 80 vs 81 characters
    - active_loans 3 vs 4
    - +3 and 0_3
    - lowercase cam-01 normalization
    - render_page() escaping
  - Observable: Inferred from the summary, since the test file itself isn't shown.
One more thing: the form excerpt has no submit button. With five text inputs, browsers won't submit on Enter, so the page can't be used as shown. The unused badge_color suggests the template may simply have been trimmed for the paste.
```

### 6.2 The findings, investigated

At least **five**. **Area:** `correctness`, `security`, `maintainability`, `testing` or
`failure handling`. **Label:** `confirmed`, `plausible` or `unsupported`. A confirmed finding's
evidence names a file in `code/` or a test case (T1…).

| # | Finding (short) | Area | What I opened or ran | Label | Evidence or why not |
| --- | --- | --- | --- | --- | --- |
| 1 | Reflected XSS in `render_page()` input attributes, `note_line`, and `decision.message` | security | Opened `code/app.py` lines 25-69 and tested `"><script>alert(1)</script>` | confirmed | `code/app.py` interpolated `vals` and `decision.message` directly into HTML without `html.escape()`. |
| 2 | `active_loans` is client-supplied rather than looked up from a server-side store | security | Opened `code/app.py` `do_POST()` and `code/loan_logic.py` `check_loan()` | confirmed | `code/app.py` passes raw form `active_loans` directly into `code/loan_logic.py`; acceptable only for a stateless demo (out of scope per §2.1). |
| 3 | Uncaught `ValueError` / `UnicodeDecodeError` and uncapped `Content-Length` in `do_POST()` | failure handling | Opened `code/app.py` lines 81-84 | confirmed | `code/app.py` calls `int(self.headers.get("Content-Length", "0"))` and `.decode("utf-8")` with no `try/except` or size cap. |
| 4 | Approval does not decrement `CATALOG` stock | correctness | Opened `code/loan_logic.py` and checked `T8` in `code/tests/test_loan_checker.py` | plausible | Intentional stateless behavior per §2.1 and `T8`, though the UI wording could be clarified as "simulated remaining stock". |
| 5 | `_parse_strict_int()` accepts `+1`, `0_1`, and non-ASCII digits; `item_id` has no length cap | correctness | Opened `code/validate.py` lines 16-39 and tested `"+1"`, `"0_1"`, `"３"` | confirmed | `code/validate.py` used Python's `int(text)` directly and had no `len(item_id)` cap until fixed in §6.4. |
| 6 | Active-loan cap split across `validate.py` (`0..3`) and `loan_logic.py` (`MAX_ACTIVE_LOANS = 2`) | maintainability | Opened `code/validate.py` line 48 and `code/loan_logic.py` line 13 | confirmed | `code/validate.py` rejects `4` as `INVALID_INPUT` while `code/loan_logic.py` rejects `2..3` as `LOAN_LIMIT_REACHED`. |
| 7 | Claim that `badge_color`, `HTTPServer`, `HOST`, `PORT`, and submit button are unused/missing | maintainability | Opened `code/app.py` lines 33-95 and ran `python app.py` | unsupported | False in the real repo: `code/app.py` uses `badge_color` (lines 34-35), `<button type="submit">` (line 69), and `HTTPServer` (line 94); only trimmed in the review paste. |
| 8 | Initial test suite only tested `check_loan()` and skipped `render_page()` escaping and `+1`/`0_1` | testing | Opened `code/tests/test_loan_checker.py` | confirmed | `code/tests/test_loan_checker.py` originally covered only `T1–T8` on `check_loan()` with no HTML escaping or strict-integer edge tests. |

### 6.3 The first fix

**Finding:** #1

**What I changed, and why:**

I imported `html` in `code/app.py` and wrapped every dynamic value rendered in `render_page()`—all five `<input value="...">` fields, `decision.status`, `decision.reason_code`, `decision.message`, and `note_line`—with `html.escape(str(v), quote=True)`. This eliminates reflected XSS when an attacker or user submits HTML or script payloads in `borrower_note` or `item_id`.

The diff (`git diff`), or `not feasible` and why:

```text
diff --git a/app.py b/app.py
index 90705df..0b57853 100644
--- a/app.py
+++ b/app.py
@@ -1,5 +1,6 @@
 """User-facing local web UI for Campus Equipment Loan Checker."""
 
+import html
 from http.server import BaseHTTPRequestHandler, HTTPServer
 from urllib.parse import parse_qs
 from loan_logic import CATALOG, check_loan
@@ -21,9 +22,11 @@ def render_page(form_values=None, decision=None) -> str:
         for cid, info in CATALOG.items()
     )
     result_html = ""
+    esc = lambda v: html.escape(str(v), quote=True)
     if decision is not None:
         badge_color = "#15803d" if decision.status == "APPROVED" else "#b91c1c"
-        note_line = f"<p><strong>Note:</strong> {vals.get('borrower_note', '')}</p>" if vals.get("borrower_note") else ""
+        note_val = vals.get("borrower_note", "")
+        note_line = f"<p><strong>Note:</strong> {esc(note_val)}</p>" if note_val else ""
         extra = (
             f"<p><strong>Remaining stock:</strong> {decision.remaining_stock} | "
             f"<strong>Due in:</strong> {decision.due_in_days} day(s)</p>"
@@ -32,8 +35,8 @@ def render_page(form_values=None, decision=None) -> str:
         )
         result_html = f"""
         <div style="margin-top:18px;padding:14px;border-radius:8px;border:2px solid {badge_color};background:#f8fafc;">
-          <h2 style="margin:0 0 8px 0;color:{badge_color};">{decision.status} ({decision.reason_code})</h2>
-          <p>{decision.message}</p>
+          <h2 style="margin:0 0 8px 0;color:{badge_color};">{esc(decision.status)} ({esc(decision.reason_code)})</h2>
+          <p>{esc(decision.message)}</p>
           {extra}
           {note_line}
         </div>
@@ -62,11 +65,11 @@ def render_page(form_values=None, decision=None) -> str:
     <tbody>{catalog_rows}</tbody>
   </table>
   <form method="POST" action="/">
-    <label>Item ID <input name="item_id" value="{vals.get('item_id', '')}"></label>
-    <label>Quantity (1–5) <input name="quantity" value="{vals.get('quantity', '')}"></label>
-    <label>Loan Days (1–14) <input name="loan_days" value="{vals.get('loan_days', '')}"></label>
-    <label>Borrower Active Loans (0–3) <input name="active_loans" value="{vals.get('active_loans', '')}"></label>
-    <label>Borrower Note (optional, max 80 chars) <input name="borrower_note" value="{vals.get('borrower_note', '')}"></label>
+    <label>Item ID <input name="item_id" value="{esc(vals.get('item_id', ''))}"></label>
+    <label>Quantity (1–5) <input name="quantity" value="{esc(vals.get('quantity', ''))}"></label>
+    <label>Loan Days (1–14) <input name="loan_days" value="{esc(vals.get('loan_days', ''))}"></label>
+    <label>Borrower Active Loans (0–3) <input name="active_loans" value="{esc(vals.get('active_loans', ''))}"></label>
+    <label>Borrower Note (optional, max 80 chars) <input name="borrower_note" value="{esc(vals.get('borrower_note', ''))}"></label>
     <button type="submit">Check Loan Eligibility</button>
   </form>
   {result_html}
```

The re-test (the real output, or the T-cases run again and their results):

```text
test_T1_normal_approved (test_loan_checker.TestLoanChecker.test_T1_normal_approved) ... ok
test_T2_boundary_max_days_exact_stock (test_loan_checker.TestLoanChecker.test_T2_boundary_max_days_exact_stock) ... ok
test_T3_boundary_loan_limit_reached (test_loan_checker.TestLoanChecker.test_T3_boundary_loan_limit_reached) ... ok
test_T4_invalid_decimal_quantity (test_loan_checker.TestLoanChecker.test_T4_invalid_decimal_quantity) ... ok
test_T5_invalid_out_of_range (test_loan_checker.TestLoanChecker.test_T5_invalid_out_of_range) ... ok
test_T6_error_out_of_stock (test_loan_checker.TestLoanChecker.test_T6_error_out_of_stock) ... ok
test_T7_error_unknown_item (test_loan_checker.TestLoanChecker.test_T7_error_unknown_item) ... ok
test_T8_repeated_stateless_call (test_loan_checker.TestLoanChecker.test_T8_repeated_stateless_call) ... ok
test_finding1_render_page_escapes_xss (test_loan_checker.TestReviewFixes.test_finding1_render_page_escapes_xss) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.003s

OK
```

### 6.4 The second fix

**Finding:** #5

**What I changed, and why:**

I updated `_parse_strict_int()` in `code/validate.py` to match `ASCII_INT_RE = re.compile(r"^-?[0-9]+$")` before calling `int(text)` and added `MAX_ITEM_ID_LEN = 32` to `validate_request()`. This rejects leading `+`, underscore separators (`0_1`), non-ASCII numerals (`３`), and arbitrarily long `item_id` values with `INVALID_INPUT`.

The diff (`git diff`), or `not feasible` and why:

```text
diff --git a/validate.py b/validate.py
index ccc388d..1a1005b 100644
--- a/validate.py
+++ b/validate.py
@@ -1,8 +1,12 @@
 """Input validation for Campus Equipment Loan Checker."""
 
 from dataclasses import dataclass
+import re
 from typing import Optional, Tuple
 
+ASCII_INT_RE = re.compile(r"^-?[0-9]+$")
+MAX_ITEM_ID_LEN = 32
+
 
 @dataclass(frozen=True)
 class LoanRequest:
@@ -21,12 +25,9 @@ def _parse_strict_int(raw: object) -> Optional[int]:
         return raw
     if isinstance(raw, str):
         text = raw.strip()
-        if not text:
-            return None
-        try:
-            return int(text)
-        except ValueError:
+        if not ASCII_INT_RE.match(text):
             return None
+        return int(text)
     return None
 
 
@@ -38,8 +39,8 @@ def validate_request(
     borrower_note: object = "",
 ) -> Tuple[Optional[LoanRequest], Optional[str]]:
     """Validate raw request fields and return (LoanRequest, None) or (None, error_message)."""
-    if not isinstance(item_id, str) or not item_id.strip():
-        return None, "item_id is required"
+    if not isinstance(item_id, str) or not item_id.strip() or len(item_id.strip()) > MAX_ITEM_ID_LEN:
+        return None, "item_id is required (max 32 characters)"
 
     qty = _parse_strict_int(quantity)
     if qty is None or not (1 <= qty <= 5):
```

The re-test (the real output, or the T-cases run again and their results):

```text
test_T1_normal_approved (test_loan_checker.TestLoanChecker.test_T1_normal_approved) ... ok
test_T2_boundary_max_days_exact_stock (test_loan_checker.TestLoanChecker.test_T2_boundary_max_days_exact_stock) ... ok
test_T3_boundary_loan_limit_reached (test_loan_checker.TestLoanChecker.test_T3_boundary_loan_limit_reached) ... ok
test_T4_invalid_decimal_quantity (test_loan_checker.TestLoanChecker.test_T4_invalid_decimal_quantity) ... ok
test_T5_invalid_out_of_range (test_loan_checker.TestLoanChecker.test_T5_invalid_out_of_range) ... ok
test_T6_error_out_of_stock (test_loan_checker.TestLoanChecker.test_T6_error_out_of_stock) ... ok
test_T7_error_unknown_item (test_loan_checker.TestLoanChecker.test_T7_error_unknown_item) ... ok
test_T8_repeated_stateless_call (test_loan_checker.TestLoanChecker.test_T8_repeated_stateless_call) ... ok
test_finding1_render_page_escapes_xss (test_loan_checker.TestReviewFixes.test_finding1_render_page_escapes_xss) ... ok
test_finding5_strict_int_and_item_id_cap (test_loan_checker.TestReviewFixes.test_finding5_strict_int_and_item_id_cap) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.001s

OK
```

---

## 7. Task 6 — security assessment

### 7.1 Threat model

| Element | For this application |
| --- | --- |
| Assets | Equipment catalog integrity (`CAM-01`, `PROJ-02`, `MIC-03` stock rules), loan eligibility decisions, local browser session, and spreadsheet formulas in Google Sheets. |
| Trust boundaries | Browser POST form → local Python HTTP server (`127.0.0.1:8000`); user-typed cells → Google Sheets formula evaluator; pasted code/notes → web AI assistant context. |
| Attack surfaces | HTTP POST fields (`item_id`, `quantity`, `loan_days`, `active_loans`, `borrower_note`), `Content-Length` header in `code/app.py`, and editable cells/sharing settings in Google Sheets. |
| Likely misuse | Injecting HTML/JS payloads via `borrower_note`, spoofing `active_loans=0` to bypass the 2-loan cap, sending malformed `Content-Length` headers, or accidentally overwriting formulas in Google Sheets. |

### 7.2 Inspection

**Result:** `ok`, `issue` or `n/a`.

| Area | What I inspected | Result | Evidence |
| --- | --- | --- | --- |
| Input / output handling | Inspected `code/validate.py` (`_parse_strict_int`, `validate_request`) and `code/app.py` (`do_POST`, `render_page`) | issue | `validate.py` now strictly enforces ASCII integers and caps `item_id` at 32 chars (Finding #5 fixed), but `do_POST()` still lacks `Content-Length` bounds and `UnicodeDecodeError` handling (Finding #3). |
| Injection or XSS | Tested `"><script>alert(1)</script>` in `render_page()` and checked formula injection in Google Sheets | ok | After Fix #1, `test_finding1_render_page_escapes_xss` confirms `<script>` is escaped to `&lt;script&gt;`; no SQL or shell execution exists in `code/`. |
| Permissions | Checked authentication and authorization on both versions | issue | Neither version authenticates borrowers; `active_loans` is client-supplied (Finding #2), and Google Sheets relies on Google account sharing permissions. |
| Public sharing | Checked network binding in `code/app.py` and Google Sheets sharing settings | ok | `code/app.py` binds exclusively to `127.0.0.1:8000` (localhost only), and the Google Sheet is kept private ("Restricted") on my personal account. |
| Secrets | Grepped `sis-06/code/` and `sis-06/lowcode/` for API keys, tokens, passwords, and `.env` files | ok | Zero secrets or `.env` files found; `check_sis.py` C2 confirms `clean`. |

### 7.3 SAST, DAST and SCA

| Kind | What it is, in my words | What I applied to this project | Result |
| --- | --- | --- | --- |
| SAST | Static Application Security Testing analyzes source code without running it to spot unsafe patterns, syntax defects, and injection sinks. | Ran `python -m py_compile` across all Python files and performed a static pattern scan of `code/` for `eval`, `exec`, `subprocess`, `os.system`, and unescaped HTML interpolation. | `py_compile` passed (0 errors); static inspection initially flagged unescaped HTML in `app.py` (fixed in §6.3) and zero dangerous `eval`/`subprocess` calls. |
| DAST | Dynamic Application Security Testing probes a running application with crafted inputs to observe runtime crashes, XSS, or validation bypasses. | Sent XSS payloads (`"><script>alert(1)</script>`) and malformed integer inputs (`+1`, `0_1`, `2.5`, `３`) through `render_page()` and `check_loan()` via `unittest` and local browser POSTs to `127.0.0.1:8000`. | All 10 tests pass after Fixes #1 and #5; XSS payload renders harmlessly as escaped text; malformed `Content-Length` handling (Finding #3) remains documented as an open issue. |
| SCA | Software Composition Analysis inventories third-party libraries and checks them against known vulnerability databases (CVEs). | Audited all `import` statements in `code/validate.py`, `code/loan_logic.py`, `code/app.py`, and `code/tests/test_loan_checker.py` plus `lowcode/campus-loan-checker.xlsx`. | Zero third-party packages used in `code/` (Python 3.13 stdlib only, 0 external CVEs); Google Sheets SaaS dependencies are opaque and cannot be audited via SCA. |

### 7.4 Agent tool permissions and prompt-injection exposure

Both Claude (`Claude Sonnet 5.5`) and Gemini (`Gemini 4 Neon`) were used through web interfaces with zero direct access to my local repository, shell, or Google account; they could only read text I explicitly pasted and could not run commands or modify files automatically. In a future autonomous or agent-connected deployment, prompt-injection exposure would arise through the free-text `borrower_note` and `item_id` fields: if an automated triage agent summarized pending loan requests or read error logs containing attacker-crafted `borrower_note` text, untrusted user input could be interpreted as model instructions unless strictly delimited and denied write/approval tool permissions.

---

## 8. Task 7 — compare the approaches

### 8.1 Time, in minutes

| Phase | Code-based | Low-code |
| --- | --- | --- |
| Setup | 5 | 4 |
| Implementation | 18 | 12 |
| Debugging | 10 | 4 |
| Testing | 7 | 6 |

### 8.2 Comparison matrix

Evidence, not opinions. **Test pass count** as `N/M`, exactly as your §5 table counts it.

| Criterion | Code-based | Low-code | Evidence |
| --- | --- | --- | --- |
| Test pass count | 8/8 | 8/8 | §5 table: all 8 cases `T1–T8` passed in `unittest` (`test_loan_checker.py`) and in Google Sheets `Test_Suite` tab (`evidence/lowcode-tests.png`). |
| Customization | High — full control over strict ASCII regex, HTML escaping, HTTP status codes, and future DB/auth hooks | Medium — nested `IF()` formulas handle validation/rules cleanly, but custom HTTP APIs, CSRF protection, and server-side lookups are impractical | `code/validate.py` added `ASCII_INT_RE` and `code/app.py` added `html.escape()` in 15 lines; Sheets cannot enforce server-side auth or custom error codes. |
| Maintainability | High — separated into `validate.py`, `loan_logic.py`, `app.py`, and 10 automated unit tests in Git | Low — all business rules live in one long nested formula duplicated across `Checker!B18` and `Test_Suite!I2:I9` | Reviewing `git diff` in §6.3–§6.4 took seconds; editing a single rule in Sheets requires updating formulas in multiple cells without diffing. |
| Security controls | High — explicit `html.escape()`, strict regex parsing, localhost binding, and full code visibility for SAST/DAST/SCA | Medium — relies on Google account sharing permissions; formulas can be accidentally overwritten by editors and SaaS internals lack SCA visibility | §7.2–§7.3: XSS and strict-int issues were verified and patched in code; Sheets relies on account-level "Restricted" access. |
| Portability / versioning | High — plain UTF-8 Python stdlib files versioned cleanly in Git with line-level diffs | Medium — exports to `.xlsx` (`lowcode/campus-loan-checker.xlsx`), but binary `.xlsx` files do not produce readable Git diffs and locale decimals (`2,5`) vary | `git diff` works natively on `code/*.py`; `campus-loan-checker.xlsx` is a binary zip archive in Git. |
| Cost | Free (Python 3 stdlib, 40 min total build/test) | Free (personal Google Sheets plan, 26 min total build/test) | §8.1 timing: low-code was 14 minutes faster initially, with zero monetary cost on either side. |

### 8.3 My selection

**Selected:** code-based

Although both versions achieved `8/8` on the common test suite and Google Sheets was 14 minutes faster to assemble initially (26 min vs. 40 min), the **code-based** Python implementation is the right choice for Campus Equipment Loan Checker. The feature requires strict input parsing, explicit security controls (`html.escape()` against reflected XSS), readable line-level Git diffs, and automated regression testing (`10/10` unit tests running in `0.001s`). As soon as the lab adds persistent inventory reservations, borrower authentication, or server-side loan counting (Finding #2), the code-based architecture extends cleanly without duplicating brittle nested spreadsheet formulas.

---

## 9. Task 8 — final engineering decision

### 9.1 Summary

| | |
| --- | --- |
| Confirmed defects | 6 confirmed findings from Task 5: reflected XSS in `code/app.py` (#1), client-supplied `active_loans` (#2), uncaught `Content-Length`/UTF-8 errors in `do_POST()` (#3), lenient `int()` parser and uncapped `item_id` (#5), split loan-limit constants (#6), and missing HTTP/XSS tests (#8). |
| Fixes | Fixed Finding #1 (`html.escape()` on all dynamic HTML outputs in `code/app.py`) and Finding #5 (`ASCII_INT_RE` strict integer check + 32-char `item_id` cap in `code/validate.py`), adding regression tests for both (`10/10` unit tests passing). |
| Remaining limitations | Stateless eligibility check does not reserve stock in a database (by design per §2.1/T8); `do_POST()` still lacks `Content-Length` bounds and `400` error handling (Finding #3); loan limit `2` vs validator max `3` remain in two files (Finding #6). |
| Residual security risks | Client-supplied `active_loans` can be spoofed until server-side borrower auth is added (Finding #2); no CSRF token on POST form; single-threaded `HTTPServer` is unsuitable for public network exposure without a reverse proxy and body size limits (Finding #3). |

### 9.2 Release decision

**Decision:** Ready with conditions

The code-based application is **Ready with conditions** for local, single-user lab-coordinator use on `127.0.0.1:8000`, but not for public multi-user deployment. All eight common test cases (`T1–T8`) pass on both implementations, and the two highest-impact code fixes—reflected XSS escaping (Finding #1) and strict ASCII integer plus `item_id` length validation (Finding #5)—are verified by automated regression tests (`10/10 PASS`). However, full production readiness requires closing Finding #3 (`Content-Length` cap and `400` handling in `code/app.py`), replacing client-supplied `active_loans` with authenticated server-side lookup (Finding #2), and adding CSRF protection.

---

## 10. Reflection

Working with two assistants—Gemini (`Gemini 4 Neon`) for scaffolding and Claude (`Claude Sonnet 5.5`) for the strictly read-only code review—made the trade-offs between code-based and low-code builds concrete. Claude's read-only review added real value by catching reflected XSS in `code/app.py` (Finding #1), uncaught `Content-Length` and UTF-8 failures in `do_POST()` (Finding #3), and Python's lenient `int()` accepting `+1`, `0_1`, and non-ASCII digits in `code/validate.py` (Finding #5).

However, Claude also made an inaccurate claim in Finding #7: it reported `badge_color`, `HTTPServer`, `HOST`, `PORT`, and the form submit button as unused or missing. Opening the real `code/app.py` and running `python app.py` proved those symbols were active and had only been trimmed from the review paste, so I labelled Finding #7 unsupported.

I personally verified every verdict by running `T1–T8` in `unittest`, loading the workbook in Google Sheets to confirm live formula evaluation (`8/8`), and testing the XSS and strict-integer fixes with two new unit tests (`10/10 PASS`). Verifying claims against real files prevented wasted work on a false positive while focusing effort on genuine security and validation gaps.

**Next improvement:** Add `Content-Length` bounds, `400 Bad Request` handling for malformed POST bodies (Finding #3), and a SQLite-backed borrower loan store (Finding #2).

---

## 11. AI evidence appendix

At least **two** complete exchanges.

### 11.1 Exchange 1

| | |
| --- | --- |
| Tool and date | Gemini, 2026-12-07 |
| Exact model | Gemini 4 Neon |
| Prompt (summary) | Scaffold the Campus Equipment Loan Checker in pure Python 3 stdlib (`validate.py`, `loan_logic.py`, `app.py`, `tests/test_loan_checker.py`) and an equivalent Google Sheets `.xlsx` workbook implementing T1–T8. |
| Output I used | Used the 3-module Python architecture (`validate.py`, `loan_logic.py`, `app.py`), `T1–T8` unit tests, and the formula-driven `campus-loan-checker.xlsx` workbook. |
| Problems I found in it | Initial `app.py` rendered form values without `html.escape()`, and `validate.py` used plain `int(text)` without rejecting `+1`/`0_1`/non-ASCII digits or capping `item_id` length. |
| Changes I made | Applied Fixes #1 and #5 after the read-only review, added `TestReviewFixes` unit tests, and tested the imported workbook live in Google Sheets. |
| Verification sources | `python -m unittest discover -s tests -v` (`10/10 PASS`), local browser run (`evidence/code-app.png`), and Google Sheets `Checker`/`Test_Suite` runs (`evidence/lowcode-sheets.png`, `evidence/lowcode-tests.png`). |

### 11.2 Exchange 2

| | |
| --- | --- |
| Tool and date | Claude, 2026-12-07 |
| Exact model | Claude Sonnet 5.5 |
| Prompt (summary) | Strictly read-only code review of `validate.py`, `loan_logic.py`, `app.py`, and test summary covering correctness, security, maintainability, testing, and failure handling, forbidding any edits. |
| Output I used | Used Findings #1 (reflected XSS), #2 (client-supplied `active_loans`), #3 (`do_POST` error handling), #5 (lenient `int()` + `item_id` cap), #6 (split loan cap), and #8 (missing HTTP/XSS tests) in §6.2–§7. |
| Problems I found in it | Finding #7 falsely reported `badge_color`, `HTTPServer`, `HOST`, `PORT`, and the submit button as unused/missing because the pasted excerpt omitted inline CSS and `if __name__ == "__main__"`. |
| Changes I made | Marked Finding #7 `unsupported` after inspecting the real `code/app.py`, fixed Findings #1 and #5 with minimal diffs, and verified both with new regression tests. |
| Verification sources | Direct inspection of `code/app.py` and `code/validate.py`, `git status` (zero edits during review), `git diff`, and `python -m unittest discover -s tests -v` (`10/10 PASS`). |

### 11.3 Checks I am keeping as FAIL or ERROR

Use the same IDs as `known_fails` in `submission.yml`. Write `none` if the run is clean.

| Check | Why it stays |
| --- | --- |
| none | All 22 checks in `tests/check_sis.py` and all 14 checks in `tests/validate_submission.py` pass. |
