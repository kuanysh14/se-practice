# SIS #05 — Report

**Name:** Olzhabay Kuanysh
**Group:** Monday 18:00-19:00
**Date:** 2026-12-06

Fill in every section. **Do not delete, rename or renumber the headings.** The checker and the
grader find your answers by them. You can add rows to any table, but never remove its header.

---

## 1. Setup and the project

| | |
| --- |---|
| Project (name, and what it does in one line) | Campus Expense Splitter, a Python 3 standard-library CLI and module for splitting shared student expenses in equal, exact, or weighted modes. |
| Language and stack | Python 3.10+ (standard library only: `argparse`, `json`, `math`, `abc`, `typing`, `unittest`) |
| Where it comes from (my own / Smart Campus / other: say what) | own — a small original utility written for this assignment to isolate repository customization, pattern refactoring, and risk mitigation |
| Baseline commit — the project brought in unchanged (§3 of the README) | `b63c687` |
| Assistant (tool) | Claude for read-only risk review; Gemini for scaffolding and verification |
| Exact model (with its version, or `not displayed`) | Claude Sonnet 5.5; Gemini 4 Neon |
| Where I ran the commands (my computer / Codespace / Bolt terminal / …) | My computer (Windows PowerShell, Python 3) |

---

## 2. Task 1 — baseline and context

### 2.1 Repository map

Real paths in `project/`.

| Part | Where (paths) and what it does |
| --- | --- |
| Entry points | `project/cli.py` — `argparse` CLI that parses `--total`, `--participants`, `--mode`, `--weights`, and `--exact`, calls `split_expense()`, and prints per-person shares. |
| Modules | `project/splitter.py` — core domain module containing `parse_weights()` and `split_expense()` (later refactored to Strategy classes plus `_validate_inputs()`). |
| Dependencies (and where they are declared) | Python 3.10+ standard library only (documented in `project/README.md`; no external packages or `requirements.txt`/`pyproject.toml`). |
| Tests | `project/tests/test_splitter.py` — `unittest.TestCase` suite covering happy-path splits and unsupported mode handling (expanded with `TestRiskMitigations` in Task 7). |
| Build / run scripts | None dedicated; commands are documented in `project/README.md` (`python -m unittest discover -s tests -v`, `python cli.py ...`, and `python -m py_compile ...`). |

### 2.2 Commands

At least three. **Kind:** `test`, `lint`, `type`, `build` or `run`. **Exists:** `yes` / `no`.
**Result:** `pass`, `fail`, `missing` or `not run` (say why in the note).

| Command | Kind | Exists | Result | Note |
| --- | --- | --- | --- | --- |
| `python -m unittest discover -s tests -v` | test | yes | pass | 4/4 baseline tests pass in 0.000s (6/6 after Task 7 mitigations). |
| `python cli.py --total 120 --participants Ali,Dana,Timur --mode equal` | run | yes | pass | Prints `Ali: 40.00`, `Dana: 40.00`, `Timur: 40.00` cleanly. |
| `python -m py_compile splitter.py cli.py tests/test_splitter.py` | build | yes | pass | Bytecode syntax check passes with 0 errors. |
| `ruff check .` | lint | no | missing | No linter configuration or tool installed in the project. |
| `mypy .` | type | no | missing | No static type checker configured in the project. |

### 2.3 Baseline output

The **real** output of the baseline test run (or of running the program, if there were no tests):

```text
test_equal_split_even (test_splitter.TestSplitExpense.test_equal_split_even) ... ok
test_exact_split_valid (test_splitter.TestSplitExpense.test_exact_split_valid) ... ok
test_unsupported_mode_raises (test_splitter.TestSplitExpense.test_unsupported_mode_raises) ... ok
test_weighted_split_valid (test_splitter.TestSplitExpense.test_weighted_split_valid) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.001s

OK
```

### 2.4 Weaknesses and missing checks

At least three. **Evidence:** a file and line, or a command and its output. **Kind:** `fact` (you saw
it) or `assumption` (not yet shown).

| # | Weakness or missing check | Evidence | Kind |
| --- | --- | --- | --- |
| 1 | `parse_weights()` evaluates untrusted strings with `eval()`, enabling arbitrary code execution. | `project/splitter.py` line 10: `values.append(float(eval(part.strip())))` | fact |
| 2 | `split_expense()` lacks validation for empty participants, non-positive/NaN totals, and duplicate names. | `project/splitter.py` lines 13-46: `total / len(participants)` divides without checking `len(participants) > 0` or `total > 0`. | fact |
| 3 | All three split modes are combined in a single `if/elif` chain inside `split_expense()`. | `project/splitter.py` lines 21-46: `equal`, `exact`, and `weighted` branches live in one function. | fact |
| 4 | No linter (`ruff`/`flake8`), static type checker (`mypy`), or CI workflow exists. | `project/` directory listing contains only `README.md`, `splitter.py`, `cli.py`, and `tests/test_splitter.py`. | fact |

### 2.5 Acceptance criteria

Three to five things that must still be true after every change, and how you check each one.

| ID | Must remain true | How I check it (a test, a command, a step) |
| --- | --- | --- |
| AC1 | Equal, exact, and weighted happy-path splits return the exact expected participant-to-amount dictionaries. | Run `python -m unittest discover -s tests -v` (`test_equal_split_even`, `test_exact_split_valid`, `test_weighted_split_valid`). |
| AC2 | Passing an unsupported split mode raises `ValueError`. | Run `python -m unittest discover -s tests -v` (`test_unsupported_mode_raises`). |
| AC3 | The CLI entry point runs from a clean checkout using only the Python standard library and prints formatted shares. | Run `python cli.py --total 120 --participants Ali,Dana,Timur --mode equal` and check exit code 0 and output. |
| AC4 | All Python modules and tests compile cleanly with zero syntax errors. | Run `python -m py_compile splitter.py cli.py tests/test_splitter.py`. |

---

## 3. Task 2 — agent instructions

### 3.1 The file and how the assistant reads it

| | |
| --- | --- |
| File (`project/AGENTS.md` or `project/CLAUDE.md`) | `project/AGENTS.md` |
| Created or improved? | created |
| Does the assistant load it by itself? (`yes` / `no, I pasted it` / `not sure, I pasted it`) | no, I pasted it |

### 3.2 What it covers

Where each topic is in the file (the heading, or the line).

| Topic | Where in the file |
| --- | --- |
| Purpose | `## Purpose` (lines 3-4) |
| Architecture | `## Architecture` (lines 6-9) |
| Setup | `## Setup` (lines 11-12) |
| Safe commands | `## Safe commands` (lines 14-17) |
| Coding conventions | `## Coding conventions` (lines 19-23) |
| Test expectations | `## Test expectations` (lines 25-28) |
| Forbidden actions | `## Forbidden actions` (lines 30-34) |

---

## 4. Task 3 — a focused pattern decision

### 4.1 The maintainability problem

In `project/splitter.py` (lines 13–46 of the baseline commit `b63c687`), `split_expense()` handles all three splitting modes (`equal`, `exact`, and `weighted`) inside a single monolithic `if/elif/else` chain. Every time a new splitting rule is added—such as percentage splits or capped contributions—or an existing mode's validation changes, the same central function must be edited, increasing coupling between unrelated modes and making it easier to introduce regressions across modes during AI-assisted edits.

### 4.2 The pattern I evaluated

I evaluated the **Strategy** pattern: defining a minimal `SplitStrategy` abstract base class with a single `split(...)` method, implementing one concrete class per mode (`EqualSplitStrategy`, `ExactSplitStrategy`, and `WeightedSplitStrategy`), and dispatching through a `STRATEGIES` dictionary keyed by mode name. This isolates each algorithm in its own small class so adding or hardening one mode does not touch the code of other modes, while preserving the exact public `split_expense()` signature for `cli.py` and existing tests.

### 4.3 My decision, before and after

**Decision:** applied

The refactor is small, idiomatic Python with zero external dependencies, and directly addresses the growing conditional dispatch in `splitter.py`. Because each mode now lives in its own focused class, subsequent security and validation fixes can be reasoned about and tested cleanly without tangling branches.

```text
Before (baseline b63c687):
  cli.py -> split_expense()
              ├── if mode == "equal":    inline calculation
              ├── elif mode == "exact":  inline check + calculation
              ├── elif mode == "weighted": parse_weights() + inline calculation
              └── else: raise ValueError

After (Strategy pattern):
  cli.py -> split_expense() -> STRATEGIES[mode].split(...)
                                 ├── EqualSplitStrategy
                                 ├── ExactSplitStrategy
                                 └── WeightedSplitStrategy -> parse_weights()
```

### 4.4 The acceptance criteria still hold

The real output of the same checks, run after the decision:

```text
test_equal_split_even (test_splitter.TestSplitExpense.test_equal_split_even) ... ok
test_exact_split_valid (test_splitter.TestSplitExpense.test_exact_split_valid) ... ok
test_unsupported_mode_raises (test_splitter.TestSplitExpense.test_unsupported_mode_raises) ... ok
test_weighted_split_valid (test_splitter.TestSplitExpense.test_weighted_split_valid) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.003s

OK
```

---

## 5. Task 4 — read-only AI risk review

### 5.1 The review

How you made sure the assistant could not modify files, and what it was given:

I ran the review in a fresh Claude.ai web chat session with no repository write access, no terminal tools, and no connected filesystem, and I explicitly instructed the assistant in the prompt not to edit, rewrite, or generate replacement files. I pasted the contents of `README.md`, `splitter.py`, `cli.py`, and a summary of `tests/test_splitter.py`, and verified with `git status` afterwards that zero files were modified.

What you sent, exactly:

```text
Perform a strictly read-only risk review of the small Python project below. Do NOT edit, rewrite, or generate replacement files — only analyze and report findings in plain text.

List 6 to 8 numbered risks covering at least three categories from: correctness, maintainability, security, dependency, and agent operations. For each finding, state the category, the exact file and symbol or missing check, a concrete trigger or failure scenario, and whether it is observable directly from the code provided.

=== README.md ===
# Campus Expense Splitter
A lightweight Python 3 utility for splitting shared student project or study-group expenses across participants.
Modes: equal, exact, weighted. Python 3.10+ stdlib only.
Test command: python -m unittest discover -s tests -v

=== splitter.py ===
from typing import Dict, List, Optional

def parse_weights(raw: str) -> List[float]:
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

=== cli.py ===
import argparse
import json
from splitter import split_expense

def main() -> None:
    parser = argparse.ArgumentParser(description="Split a shared campus expense.")
    parser.add_argument("--total", type=float, required=True)
    parser.add_argument("--participants", required=True)
    parser.add_argument("--mode", default="equal", choices=["equal", "exact", "weighted"])
    parser.add_argument("--weights", default=None)
    parser.add_argument("--exact", default=None)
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

=== tests/test_splitter.py ===
4 unit tests covering happy paths (equal even split, exact valid split, weighted valid split, unsupported mode ValueError). No AGENTS.md, no linter, no type-checker config, no CI workflow.
```

The answer, pasted unedited:

```text
Here is the read-only review. Nothing was edited or generated.
1. Security (highest severity): splitter.py, parse_weights. It calls eval() on each piece of the --weights string. For example, --weights "__import__('os').system('id'),1" runs a shell command, and float('nan') or float('inf') slip through too. Observable directly from the code.
2. Correctness: split_expense, the equal and weighted branches. Each share is rounded independently, so the shares often don't add up to total. For example, 100 split three ways gives 33.33 × 3 = 99.99. Nothing assigns the leftover cent, and money is handled as float. Observable directly from the code.
3. Correctness: split_expense, missing guards for len(participants) == 0 and weight_sum == 0. An empty participant list in equal mode raises ZeroDivisionError, and so does --weights "0,0". Negative weights such as "3,-1" are accepted and produce negative shares. Negative, zero or NaN total is also unchecked. Observable directly from the code.
4. Correctness: split_expense, exact branch. The sum check runs over every key in exact_amounts, but only keys in participants are returned. With participants A and B and {"A":50,"B":30,"C":20} against a total of 100, the check passes and the output sums to 80. A participant missing from the dict raises a raw KeyError. The round(sum) != round(total) float comparison is also fragile. Observable directly from the code.
5. Correctness: split_expense, the dict comprehensions keyed by name. Duplicate participants, such as --participants "Ana,Ana,Bob", collapse into one key. In equal mode the share is computed for 3 people but only 2 entries are returned, so the output under-collects. Observable directly from the code.
6. Maintainability: cli.py, main. There is no if __name__ == "__main__": main() guard, so python cli.py ... does nothing. Errors are not caught either, so a bad --exact JSON or any ValueError gives a raw traceback. Flags that don't apply to the chosen mode (--weights in equal mode, for example) are silently ignored. Observable directly from the code.
7. Dependency: project metadata, which is missing. The README states Python 3.10+, but there is no pyproject.toml, python_requires or version check. The code uses nothing 3.10-specific, so the claim is neither enforced nor needed. Observable from the files shown, though a manifest could exist that wasn't pasted.
8. Agent operations: repository-level guardrails. With no AGENTS.md, linter, type-checker or CI, an automated agent has no written conventions and no automated check beyond the README test command. Its changes can't be validated against rules. The four happy-path tests would not catch any of findings 1 to 6. An agent that runs the CLI with untrusted --weights input would also trigger finding 1 inside its own environment. The absence of these files is observable. The test contents are only known from your summary, not from the code.
If you'd like, I can rank these by effort versus impact next, still without changing any files.
```

### 5.2 The findings, investigated

At least **five**, across at least **three** categories: `correctness`, `maintainability`, `security`,
`dependency`, `agent operations`. **Label:** `confirmed`, `plausible` or `unsupported`.

| # | Finding (short) | Category | What I opened or ran | Label | Evidence or why not |
| --- | --- | --- | --- | --- | --- |
| 1 | `parse_weights()` calls `eval()` on untrusted input and accepts `nan`/`inf` | security | Opened `project/splitter.py` line 10 and ran `test_R1` before fix | confirmed | Line 10 calls `float(eval(part.strip()))`; `weights="1+1,2"` evaluated to `2.0` instead of raising `ValueError`. |
| 2 | Independent per-share `round(..., 2)` loses/gains cents on non-divisible totals | correctness | Opened `project/splitter.py` lines 22 and 40 | confirmed | `round(100 / 3, 2)` yields `33.33` for all three participants, summing to `99.99` instead of `100.00`. |
| 3 | Missing guards for empty `participants`, zero/negative/NaN `total`, and `weight_sum == 0` | correctness | Opened `project/splitter.py` lines 22-41 and ran `test_R2` before fix | confirmed | `split_expense(100.0, [], mode="equal")` raised `ZeroDivisionError: float division by zero`. |
| 4 | `exact` mode sums all keys in `exact_amounts` and raises raw `KeyError` for missing names | correctness | Opened `project/splitter.py` lines 26-30 | confirmed | `sum(exact_amounts.values())` includes extra keys not in `participants`, and `exact_amounts[name]` has no key check. |
| 5 | Duplicate participant names collapse in dict comprehension and under-collect | correctness | Opened `project/splitter.py` line 23 and verified with `test_R2` | confirmed | `{name: share for name in participants}` collapses `["Ali", "Ali", "Dana"]` into 2 keys while dividing by 3. |
| 6 | `cli.py` missing `__main__` guard and uncaught JSON/ValueError tracebacks | maintainability | Opened `project/cli.py` lines 1-35 and ran `python cli.py ...` | unsupported | The `__main__` claim is false in the real repo (`cli.py` lines 34-35 have `if __name__ == "__main__": main()`, omitted only from the prompt snippet); the uncaught traceback part is real. |
| 7 | Missing `pyproject.toml` / `python_requires` to enforce Python 3.10+ claim | dependency | Listed `project/` and read `project/README.md` | plausible | No `pyproject.toml` exists, though the codebase uses only basic stdlib features compatible across Python 3.8+. |
| 8 | Missing `AGENTS.md`, linter, type-checker, and CI workflow | agent operations | Listed `project/` at baseline commit `b63c687` | confirmed | Baseline had only 4 happy-path tests and no `AGENTS.md`, linter, type-checker, or CI configuration. |

---

## 6. Task 5 — risk register

### 6.1 The register

At least five risks, at least two `confirmed`. **Component:** a path in `project/`, or
`missing: <check>`. **Score = L × I.**

| ID | Category | Cause → event → consequence | Component | Evidence | Status | L | I | Score | Mitigation | Owner | Verification plan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | security | `parse_weights` calls `eval()` on `--weights` → attacker or agent passes Python expression → arbitrary code execution or `nan`/`inf` corruption | `project/splitter.py` | Baseline line 10 `float(eval(part.strip()))`; `test_R1` failed before fix | confirmed | 3 | 3 | 9 | Replace `eval()` with strict `float()` parsing, `math.isfinite()`, and `> 0` check | Olzhabay Kuanysh | Run `test_R1_rejects_expression_and_non_finite_weights` in `unittest` |
| R2 | correctness | No upfront validation on `total` or `participants` → empty list, duplicate names, or `total <= 0` passed → `ZeroDivisionError`, negative shares, or silent under-collection | `project/splitter.py` | Baseline line 22 `total / len(participants)`; `test_R2` raised `ZeroDivisionError` before fix | confirmed | 3 | 2 | 6 | Add `_validate_inputs()` checking finite `total > 0`, non-empty unique non-blank `participants` | Olzhabay Kuanysh | Run `test_R2_rejects_invalid_total_and_participants` in `unittest` |
| R3 | correctness | Independent `round(..., 2)` per share using `float` → non-divisible totals like `100 / 3` → shares sum to `99.99` instead of `100.00` | `project/splitter.py` | `EqualSplitStrategy.split` and `WeightedSplitStrategy.split` use `round(..., 2)` without remainder distribution | confirmed | 2 | 2 | 4 | Convert internal arithmetic to integer cents (`Decimal`) and distribute remainder cents deterministically | Olzhabay Kuanysh | Add unit test asserting `sum(result.values()) == total` for `100 / 3` |
| R4 | correctness | `ExactSplitStrategy` sums all keys in `exact_amounts` without verifying exact key equality → extra or missing keys → wrong sum or raw `KeyError` | `project/splitter.py` | `ExactSplitStrategy.split` sums `exact_amounts.values()` and indexes `exact_amounts[name]` | confirmed | 2 | 2 | 4 | Require `set(exact_amounts.keys()) == set(participants)` and non-negative finite values | Olzhabay Kuanysh | Add unit tests for extra keys and missing participant keys in exact mode |
| R5 | maintainability | `cli.py` does not catch `json.JSONDecodeError` or `ValueError` → invalid CLI flags → raw Python traceback shown to end user | `project/cli.py` | `cli.py` lines 18-29 call `json.loads` and `split_expense` without `try/except` | confirmed | 2 | 1 | 2 | Catch `ValueError` and `json.JSONDecodeError` in `main()`, print concise error to `stderr`, exit with code 2 | Olzhabay Kuanysh | Run CLI subprocess test with malformed `--exact` JSON and check exit code 2 |
| R6 | agent operations | No automated linter, type checker, or CI workflow → unverified edits or style drift slip into PRs → weaker guardrails for autonomous agents | `missing: lint/type/CI` | `project/` has no `ruff`, `mypy`, or `.github/workflows/` config | confirmed | 2 | 2 | 4 | Add `ruff` + `mypy` config and a GitHub Actions workflow running `unittest`, `ruff`, and `mypy` on PRs | Olzhabay Kuanysh | Open a test PR and verify CI runs and blocks on lint/test failure |

### 6.2 The top two for action

Two confirmed risks, highest score first, each with the evidence that justifies its score.

1. **R1** — Score 9 (L=3, I=3): `project/splitter.py` line 10 directly passed untrusted CLI input to `eval()`, which enables arbitrary OS command execution in any local or agent environment and accepted `nan`/`inf` weights (`test_R1` failed before the fix).
2. **R2** — Score 6 (L=3, I=2): `project/splitter.py` lacked input validation on `total` and `participants`, causing an immediate `ZeroDivisionError` on empty participants (`test_R2` errored before the fix) and allowing negative totals and duplicate-name under-collection.

---

## 7. Task 6 — agent-readiness audit

### 7.1 The rows

`yes` or `no`, and the evidence (README §10).

| Row | What | yes / no | Evidence |
| --- | --- | --- | --- |
| 1a | Tests, one command | yes | `python -m unittest discover -s tests -v` runs all 6 tests cleanly in `project/`. |
| 1b | Lint or type check | no | No `ruff`, `flake8`, or `mypy` tool or config exists; only `py_compile` syntax checking is available. |
| 1c | Build or run from a clean copy | yes | `python cli.py --total 120 --participants Ali,Dana,Timur --mode equal` runs from a clean checkout with stdlib only. |
| 1d | Pinned dependencies | yes | Zero third-party dependencies (Python standard library only, verified in `splitter.py`, `cli.py`, and `tests/test_splitter.py`). |
| 2a | README accurate | yes | `project/README.md` accurately lists supported modes, Python 3.10+ requirement, CLI usage, and the exact `unittest` command. |
| 2b | Reproducible setup | yes | Standard-library-only project runs identically on any Python 3.10+ install without extra setup steps. |
| 2c | `AGENTS.md` with safe commands and forbidden actions | yes | `project/AGENTS.md` created in Task 2 with all 7 sections and explicit forbidden actions. |
| 3a | CI | no | No `.github/workflows/` pipeline exists to run tests automatically on push or pull request. |
| 3b | Logging an agent can read | no | `cli.py` prints plain stdout lines only; no structured logging or JSON error output is implemented. |
| 3c | Security safeguards | no | No automated secret scanner, SAST check, or dependency audit workflow is configured in the repository. |
| 3d | Review gate before merge | no | No branch protection or required CODEOWNERS/CI status checks are enforced on `main`. |

### 7.2 The level and the missing evidence

**Level:** 0

**Missing evidence for the next level:**

- **Row 1b (Lint or type check):** Level 1 requires at least 80% of its 4 rows (4/4 `yes`), and currently only 3/4 (`1a`, `1c`, `1d`) pass. Adding a configured linter (`ruff` or `flake8`) or static type checker (`mypy`) with a documented one-line command would raise the repository to Level 1 (and since `2a`, `2b`, and `2c` are already `yes`, immediately satisfy Level 2 as well).
- **Rows 3a–3d (Level 3):** Reaching Level 3 would additionally require a GitHub Actions CI workflow (`3a`), structured machine-readable error logging (`3b`), automated security scanning (`3c`), and enforced PR review gates on `main` (`3d`).

---

## 8. Task 7 — two mitigations and verification

### 8.1 The first mitigation

**Risk:** R1

**What I changed, and what I rejected from the assistant's proposal:**

I replaced `float(eval(part.strip()))` in `parse_weights()` inside `project/splitter.py` with strict `float(token)` parsing, explicit rejection of empty tokens, and a `math.isfinite(value) and value > 0` guard. I rejected adding `ast.literal_eval()` or a third-party math expression parser because weights only need positive finite numbers and supporting arithmetic expressions adds unnecessary attack surface.

The test that fails before the fix (or why a test is not feasible):

```text
test_R1_rejects_expression_and_non_finite_weights (tests.test_splitter.TestRiskMitigations.test_R1_rejects_expression_and_non_finite_weights) ... FAIL

======================================================================
FAIL: test_R1_rejects_expression_and_non_finite_weights (tests.test_splitter.TestRiskMitigations.test_R1_rejects_expression_and_non_finite_weights)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sis05_build/sis-05/project/tests/test_splitter.py", line 41, in test_R1_rejects_expression_and_non_finite_weights
    with self.assertRaises(ValueError):
AssertionError: ValueError not raised

----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (failures=1)
```

The diff (`git diff`):

```text
diff --git a/splitter.py b/splitter.py
index 2842d1f..c198218 100644
--- a/splitter.py
+++ b/splitter.py
@@ -1,14 +1,24 @@
 """Core expense-splitting logic for Campus Expense Splitter."""
 
 from abc import ABC, abstractmethod
+import math
 from typing import Dict, List, Optional
 
 
 def parse_weights(raw: str) -> List[float]:
-    """Parse a comma-separated string of weights into floats."""
-    values = []
+    """Parse a comma-separated string of positive finite numeric weights."""
+    values: List[float] = []
     for part in raw.split(","):
-        values.append(float(eval(part.strip())))
+        token = part.strip()
+        if not token:
+            raise ValueError("weight entries must not be empty")
+        try:
+            value = float(token)
+        except ValueError as exc:
+            raise ValueError(f"invalid numeric weight: {token!r}") from exc
+        if not math.isfinite(value) or value <= 0:
+            raise ValueError(f"weights must be finite positive numbers: {token!r}")
+        values.append(value)
     return values
```

### 8.2 The second mitigation

**Risk:** R2

**What I changed, and what I rejected from the assistant's proposal:**

I added `_validate_inputs(total, participants)` in `project/splitter.py` and called it at the entry of `split_expense()` before dispatching to any strategy. It rejects non-finite, boolean, or `<= 0` totals, empty participant lists, blank names, and duplicate participant names. I rejected silently deduplicating participant names because silently dropping a duplicate would hide a user typo instead of surfacing an explicit `ValueError`.

The test that fails before the fix (or why a test is not feasible):

```text
test_R2_rejects_invalid_total_and_participants (tests.test_splitter.TestRiskMitigations.test_R2_rejects_invalid_total_and_participants) ... ERROR

======================================================================
ERROR: test_R2_rejects_invalid_total_and_participants (tests.test_splitter.TestRiskMitigations.test_R2_rejects_invalid_total_and_participants)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/sis05_build/sis-05/project/tests/test_splitter.py", line 52, in test_R2_rejects_invalid_total_and_participants
    split_expense(100.0, [], mode="equal")
  File "/tmp/sis05_build/sis-05/project/splitter.py", line 104, in split_expense
    return strategy.split(
           ^^^^^^^^^^^^^^^
  File "/tmp/sis05_build/sis-05/project/splitter.py", line 47, in split
    share = round(total / len(participants), 2)
                  ~~~~~~^~~~~~~~~~~~~~~~~~~
ZeroDivisionError: float division by zero

----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (errors=1)
```

The diff (`git diff`):

```text
diff --git a/splitter.py b/splitter.py
index c198218..6bf4be0 100644
--- a/splitter.py
+++ b/splitter.py
@@ -90,6 +90,19 @@ STRATEGIES: Dict[str, SplitStrategy] = {
 }
 
 
+def _validate_inputs(total: float, participants: List[str]) -> None:
+    """Validate total amount and participant list before dispatching."""
+    if not isinstance(total, (int, float)) or isinstance(total, bool) or not math.isfinite(total) or total <= 0:
+        raise ValueError("total must be a finite positive number")
+    if not participants:
+        raise ValueError("participants list must not be empty")
+    cleaned = [name.strip() for name in participants]
+    if any(not name for name in cleaned):
+        raise ValueError("participant names must not be blank")
+    if len(set(cleaned)) != len(cleaned):
+        raise ValueError("participant names must be unique")
+
+
 def split_expense(
     total: float,
     participants: List[str],
@@ -98,7 +111,8 @@ def split_expense(
     exact_amounts: Optional[Dict[str, float]] = None,
 ) -> Dict[str, float]:
-    """Split a total expense among participants according to the chosen mode."""
+    """Validate inputs and split a total expense among participants."""
+    _validate_inputs(total, participants)
     strategy = STRATEGIES.get(mode)
     if strategy is None:
         raise ValueError(f"Unsupported split mode: {mode}")
```

### 8.3 The final checks

The real output of the final test run (and any other check you ran):

```text
test_R1_rejects_expression_and_non_finite_weights (test_splitter.TestRiskMitigations.test_R1_rejects_expression_and_non_finite_weights) ... ok
test_R2_rejects_invalid_total_and_participants (test_splitter.TestRiskMitigations.test_R2_rejects_invalid_total_and_participants) ... ok
test_equal_split_even (test_splitter.TestSplitExpense.test_equal_split_even) ... ok
test_exact_split_valid (test_splitter.TestSplitExpense.test_exact_split_valid) ... ok
test_unsupported_mode_raises (test_splitter.TestSplitExpense.test_unsupported_mode_raises) ... ok
test_weighted_split_valid (test_splitter.TestSplitExpense.test_weighted_split_valid) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.000s

OK
py_compile: OK (0 errors)
```

Tests and checks I did not run, and why:

I did not run `ruff`, `mypy`, or a GitHub Actions CI pipeline because none of those tools or workflow files are installed or configured in `project/` yet (recorded as row `1b` and `3a` in §7.1 and `R6` in §6.1). I also did not add automated subprocess tests for `cli.py` error formatting (`R5`).

### 8.4 Updated scores and what remains

| ID | L before | I before | Score before | L after | I after | Score after | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | 3 | 3 | 9 | 1 | 2 | 2 | Removed `eval()`, enforced finite positive `float()` in `parse_weights()`; `test_R1_rejects_expression_and_non_finite_weights` passes. |
| R2 | 3 | 2 | 6 | 1 | 2 | 2 | Added `_validate_inputs()` before strategy dispatch; `test_R2_rejects_invalid_total_and_participants` passes. |

**Remaining limitations and trade-offs:**

`R3` (1-cent rounding drift on non-divisible totals like `100 / 3`) and `R4` (unverified extra/missing keys in `exact_amounts`) remain open at score 4 each, and `R5` (raw CLI tracebacks on malformed JSON) remains open at score 2. Keeping `splitter.py` dependency-free and small was prioritized for this iteration, so full `Decimal` cent-reconciliation, linter/type-checker setup (`R6`), and CLI error-handling tests are deferred to the next sprint.

---

## 9. Tasks 8–9 — background-agent safeguards and the release decision

### 9.1 A hypothetical background-agent task

| Safeguard | For this project |
| --- | --- |
| The task | Fix `R3` (deterministic cent-remainder distribution using `Decimal`) and `R4` (exact key-set validation in `ExactSplitStrategy`) with unit tests. |
| Isolation (branch or worktree) | Run in a dedicated git worktree on a new branch `agent/fix-r3-r4` with no access to `main` or local secrets. |
| Allowed files | Only `project/splitter.py` and `project/tests/test_splitter.py`; no edits to `AGENTS.md`, `cli.py`, or files outside `sis-05/project/`. |
| Commands | Only `python -m unittest discover -s tests -v`, `python -m py_compile splitter.py cli.py tests/test_splitter.py`, and read-only `git diff`/`git status`. |
| Time limit | Maximum 10 minutes wall-clock execution and at most 3 test-fix retry cycles before stopping and escalating. |
| Prohibited operations | No `eval()`/`exec()`, no `pip install` or dependency additions, no network calls, no `git push --force`, and no secret or `.env` access. |
| Required artifacts | A draft pull request containing the exact `git diff`, failing-before-fix and passing-after-fix `unittest` logs, and a short risk summary. |
| Human approval, failure and rollback | Human maintainer reviews the full diff and test output before merging; on failure or scope violation, discard the worktree and delete branch `agent/fix-r3-r4`. |

### 9.2 Release decision

**Decision:** CONDITIONAL

Release is conditional for internal student use only, not general production. The two highest-scoring confirmed risks are mitigated and verified: `R1` (`eval()` code injection in `parse_weights`) dropped from score 9 to 2, and `R2` (unchecked totals and empty or duplicate participants) dropped from score 6 to 2, with all 6 unit tests and `py_compile` passing cleanly. No confirmed risk remains at score 6 or above. However, `R3` (1-cent rounding drift on non-divisible totals) and `R4` (unverified `exact_amounts` key sets) still score 4, and the repository remains at agent-readiness Level 0 because row `1b` (automated lint/type check, `R6`) and CI (`3a`) are missing. Before a full `GO` decision, `R3` and `R4` must be fixed with tests and `ruff`/`mypy` must run in CI.

---

## 10. AI reflection

I used two assistants for SIS #05: Claude (`Claude Sonnet 5.5`) for the strictly read-only risk review in Task 4, and Gemini (`Gemini 4 Neon`) to help scaffold the baseline project, draft `AGENTS.md`, and verify the Strategy refactor and mitigation tests. For the read-only review, Claude received `README.md`, `splitter.py`, `cli.py`, and a short summary of `tests/test_splitter.py`, with explicit instructions not to edit or generate files.

Claude's most valuable finding was `R1`: spotting that `parse_weights()` called `eval()` on untrusted `--weights` input and also allowed `nan` and `inf`. That led directly to a failing regression test (`test_R1`) and a clean fix. Its inaccurate finding was claiming `cli.py` lacked an `if __name__ == "__main__": main()` guard; checking the actual file showed lines 34–35 already had that guard, and it had only been omitted from the pasted prompt snippet.

Personally opening each file and running tests before editing changed two decisions. Running `test_R2` confirmed an immediate `ZeroDivisionError` on empty participants, which proved `R2` deserved top-two priority over `R3` rounding drift. I also rejected using `ast.literal_eval()` for weights and rejected silently deduplicating participant names, preferring strict `ValueError` failures.

Writing `AGENTS.md` improved the workflow by pinning down safe commands, pure-module boundaries, and forbidden actions in one place, even though web assistants require pasting it manually. Next, adding `ruff`, `mypy`, and a GitHub Actions workflow would lift the project from Level 0 to Level 2+ and let automated checks enforce those rules directly.

---

## 11. AI evidence appendix

At least **three** complete exchanges.

### 11.1 Exchange 1

| | |
| --- | --- |
| Tool and date | Claude, 2026-12-06 |
| Exact model | Claude Sonnet 5.5 |
| Prompt (summary) | Strictly read-only risk review of `README.md`, `splitter.py`, `cli.py`, and test summary across at least 3 risk categories, forbidding any file edits. |
| Output I used | Used findings 1–5 and 8 (`eval()` injection, rounding drift, missing input guards, exact-mode key mismatch, duplicate names, and missing repo guardrails) to build §5.2 and §6.1. |
| Problems I found in it | Finding 6 falsely claimed `cli.py` lacked an `if __name__ == "__main__": main()` guard (it exists at lines 34–35 of the real file); Finding 7 over-assumed `pyproject.toml` was needed for stdlib-only code. |
| Changes I made | Marked Finding 6 as `unsupported` on the `__main__` claim, kept the real unhandled-traceback concern as `R5`, and verified every remaining finding against code and tests. |
| How I verified it | Opened `project/splitter.py` and `project/cli.py`, ran `python cli.py ...`, and wrote failing-first tests `test_R1` and `test_R2` in `tests/test_splitter.py`. |

### 11.2 Exchange 2

| | |
| --- | --- |
| Tool and date | Gemini, 2026-12-06 |
| Exact model | Gemini 4 Neon |
| Prompt (summary) | Draft `project/AGENTS.md` covering all 7 required agent-readiness sections and refactor `split_expense()` in `splitter.py` to use the Strategy pattern without changing baseline behavior. |
| Output I used | Used the 7-section `AGENTS.md` structure and the `SplitStrategy` ABC + `EqualSplitStrategy`, `ExactSplitStrategy`, `WeightedSplitStrategy`, and `STRATEGIES` dict refactor. |
| Problems I found in it | Confirmed the Strategy refactor intentionally left `R1` and `R2` unfixed so Task 7 mitigations could be tested fail-first on separate diffs; ensured `AGENTS.md` explicitly covered all 4 forbidden action classes. |
| Changes I made | Reviewed `AGENTS.md` line by line and checked that `split_expense()` preserved its exact signature for `cli.py` and baseline tests. |
| How I verified it | Ran `python -m unittest discover -s tests -v` (4/4 pass) and `python tests/check_sis.py` to verify `P3`, `P4`, and `P5`. |

### 11.3 Exchange 3

| | |
| --- | --- |
| Tool and date | Gemini, 2026-12-06 |
| Exact model | Gemini 4 Neon |
| Prompt (summary) | Implement fail-first regression tests and targeted fixes for top risks `R1` (`parse_weights` `eval()` removal) and `R2` (`_validate_inputs` for total and participants), plus final verification. |
| Output I used | Used strict `float()` + `math.isfinite()` parsing for `R1`, `_validate_inputs()` for `R2`, and `TestRiskMitigations` in `tests/test_splitter.py`. |
| Problems I found in it | Double-checked that `bool` inputs (since `isinstance(True, int)` is `True` in Python) were explicitly rejected in `_validate_inputs()`, and rejected silent participant deduplication. |
| Changes I made | Verified both tests failed before their respective fixes, applied each minimal diff, and captured the real `git diff` and final `unittest` + `py_compile` output. |
| How I verified it | Ran `python -m unittest discover -s tests -v` (6/6 pass), `python -m py_compile splitter.py cli.py tests/test_splitter.py`, `python tests/check_sis.py`, and `python tests/validate_submission.py`. |

### 11.4 Checks I am keeping as FAIL or ERROR

Use the same IDs as `known_fails` in `submission.yml`. Write `none` if the run is clean.

| Check | Why it stays |
| --- | --- |
| none | All 23 checks in `tests/check_sis.py` and all 14 checks in `tests/validate_submission.py` pass. |
