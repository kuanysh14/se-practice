# AI Usage Disclosure — Week 12

Required by the course academic policy (Generative AI use level **D — AI-integrated**).
You are responsible for the accuracy, testing and integrity of everything you submit,
including anything an AI tool produced.

| Tool | Exact model / plan | Used for | Which files it touched |
| --- |---| --- |---|
| Claude | Claude Sonnet 5.5 | the code-based build, with the deck's implementation prompt (Task 3) | `app/src/domain/availability.ts`, `app/src/domain/fixtures.ts`, `app/src/ui/AvailabilityForm.tsx`, `app/src/domain/availability.test.ts`, `app/src/ui/AvailabilityForm.test.tsx` |
| None (manual formulas) | N/A | the low-code build: the builder's own AI, if you used it (Task 4) | none — built with explicit Google Sheets formulas (`lowcode/smart-campus-checker.xlsx`) |
| Claude | Claude Sonnet 5.5 | the comparison, with the deck's comparison prompt (Part 8) | none, a chat |
| Google Gemini | Gemini 4 Neon | drafting the Google Sheets formula workbook (`smart-campus-checker.xlsx`) and verifying `check_comparison.py` / `validate_submission.py` | `lowcode/smart-campus-checker.xlsx`, `lab-report.md` |

**Every file the assistant changed in Task 3 was reviewed by me before I accepted it (§4.4):** yes

**The contract and T1–T8's expected results were committed before either build:** yes

**No booking rule was changed to make one build pass:** yes

**No simulated, mocked or hand-typed result is counted as a PASS in §6:** yes

**I tested only my own builds and my own account in §8:** yes

**I labelled every claim in §9.3 after checking it myself:** yes

**I used another assistant as well (to explain an error, to draft text in lab-report.md, …):** yes
I used Google Gemini (`Gemini 4 Neon`) to help design the locale-independent spreadsheet formulas in `lowcode/smart-campus-checker.xlsx` and structure `lab-report.md`.

**Every terminal output in lab-report.md was pasted from a real run, unedited:** yes

**Anything I accepted from the AI without fully understanding it:**
None, I reviewed `availability.ts`, `fixtures.ts`, and `AvailabilityForm.tsx`, ran `npm test` (26/26) and `npm audit` locally, verified all 8 tests (`T1`–`T8`) in Google Sheets, and checked every comparison claim in §9.3.

Signed: Olzhabay Kuanysh
Date: 2026-12-04
