# AI Usage Disclosure — SIS #06

Required by the course academic policy (Generative AI use level **D — AI-integrated**).
You are responsible for the accuracy, testing and integrity of everything you submit,
including anything an AI tool produced.

| Tool | Exact model / plan | Used for | Which files it touched |
| --- | --- | --- |---|
| Gemini | Gemini 4 Neon | code-based implementation (Task 2) and low-code `.xlsx` formula workbook (Task 3) | `code/validate.py`, `code/loan_logic.py`, `code/app.py`, `code/tests/test_loan_checker.py`, `code/README.md`, `lowcode/campus-loan-checker.xlsx` (all reviewed and tested locally) |
| Claude | Claude Sonnet 5.5 | read-only code review (Task 5) | none, "do not modify files" |
| Gemini | Gemini 4 Neon | applying Fixes #1 and #5 and structuring `report.md` | `code/app.py`, `code/validate.py`, `code/tests/test_loan_checker.py`, `report.md` (all verified locally) |

**The low-code platform's built-in AI:** not used

**The code review ran in a mode where the assistant could not modify files, and `git status`
showed no change afterwards:** yes

**Every finding in report.md §6.2 was labelled after I opened the file or ran the case myself:** yes

**The eight test cases in report.md §5 were written before I built either version:** yes

**No simulated or mocked result is counted as PASS:** yes

**I tested only my own application, on my own machine or my own free account:** yes

**The acceptance criteria, the labels, the verdicts, the threat model, the selection, the decision
and the reflection are my own judgement, written by me:** yes

**Every output in report.md was pasted from a real run, unedited:** yes

**No real credentials, payment details, student records or personal data are anywhere in `sis-06/`:** yes

**Anything I accepted from the AI without fully understanding it:**
None, I reviewed every line of `validate.py`, `loan_logic.py`, `app.py`, `test_loan_checker.py`, and the Google Sheets formulas, verified all 8 test cases on both platforms, and ran all local checks myself.

Signed: Olzhabay Kuanysh
Date: 2026-12-07
