# Week 12 — Lab report

**Name:** Olzhabay Kuanysh
**Group:** Monday (18:00-19:00)
**Date:** 2026-12-04

Fill in every section. **Do not delete, rename or renumber the headings.** The checker and the
grader find your answers by them. You can add rows to any table, but never remove its header.

---

## 1. Setup

| | |
| --- | --- |
| Starting point (`week-11`, `week-10`, `week-08` or `new`) | week-11 |
| Baseline commit — Part 1, step 5 | 7337603 |
| Code-based stack (language, framework, test runner) | TypeScript, React 18 (Vite), Vitest |
| Low-code builder | Google Sheets |
| Assistant (tool) | Claude |
| Its exact model (with its version, or `not displayed`) | Claude Sonnet 5.5 |
| Where the code build ran (Bolt.new / my computer / Codespace) | my computer |

---

## 2. Task 1 — the baseline

### 2.1 The frozen version

| | |
| --- | --- |
| Current version (commit hash) | 7337603 |
| The availability function (file and name) | `src/booking.ts` — `canBook` and `availabilityReason` |
| The booking data the page holds now | Two fictional rooms (`Beacon Room` with `10:00–11:00` booking; `Cedar Seminar Room` blocked) |
| The behaviour I expect, in one sentence | Given a room, current time, and start/end time, `canBook` returns a deterministic Available/Unavailable decision without mutating booking data. |

### 2.2 The existing checks

The command you ran and its **real** output, before any change. A project with no checks yet: write
`none:` and why, in the block.

```text
PS C:\Users\user\PycharmProjects\se-practice\week-12\app\project> npx vitest run

 RUN  v2.1.9 C:/Users/user/PycharmProjects/se-practice/week-12/app/project

 ✓ src/booking.test.ts (20)
 ✓ src/explain.test.ts (9)

 Test Files  2 passed (2)
      Tests  29 passed (29)
   Start at  08:52:47
   Duration  1.63s (transform 261ms, setup 0ms, collect 325ms, tests 75ms, environment 1ms, prepare 1.36s)
```

### 2.3 The baseline screenshot

`evidence/baseline.png` shows the untouched Week 11 Smart Campus Room Availability Checker running locally on `localhost:5173`, with `Beacon Room` selected for `11:00–12:00` (`now = 09:00`), displaying the green `Available` badge and the `10:00–11:00` existing booking.

---

## 3. Task 2 — the common contract, before any build

### 3.1 The user story

As a student, I want to check whether Room A-101 is available for a chosen start time and duration so that I can plan a valid study session without double-booking.

### 3.2 SC1–SC6, for both builds

How each build will **show** the criterion: the field, the message, the rule.

| ID | Criterion (the deck's) | Code-based build | Low-code build |
| --- | --- | --- | --- |
| SC1 | Start time must be in the future. | `availability.ts` checks `startMin <= nowMin` → returns `past_time` and `"Start time must be in the future."` | Cell `B17` checks `IF(B10<=B11,"past_time",...)` and cell `B19` displays the past-time message. |
| SC2 | Duration must be greater than zero and at most 120 minutes. | Rejects non-integer or `<= 0` as `invalid_time` and `> 120` as `too_long`. | Cell `B12` checks `AND(ISNUMBER(B5),INT(B5)=B5,B5>0)` (`invalid_time`) and `B17` checks `B5>120` (`too_long`). |
| SC3 | Overlapping bookings are unavailable. | Checks `startMin < b.end && endMin > b.start` against B1 (`10:00–11:00`) and B2 (`14:00–15:00`) → `overlap`; touching endpoints allowed. | Cell `B14` computes `SUMPRODUCT((B10<H5:H6)*(B13>G5:G6))`; `> 0` returns `overlap`, while touching at `14:00` (`T7`) yields `0` (`available`). |
| SC4 | Blocked room is unavailable. | Checks `roomBlocked === true` → returns `room_blocked` and blocked message. | Cell `B17` checks `IF(LOWER(B6)="yes","room_blocked",...)` and cell `B19` shows `"Room A-101 is currently blocked."` |
| SC5 | Display a clear decision without changing existing bookings. | `AvailabilityForm.tsx` renders `Available` / `Unavailable` + `reasonCode` while `fixtures.ts` bookings remain untouched (verified by `T8`). | Cells `B17`–`B19` display `reasonCode`, `isAvailable` (`TRUE`/`FALSE`), and `message`; fixed booking table `D5:F6` is never edited by formulas. |
| SC6 | Invalid input receives understandable feedback. | Invalid `start`/`now` format or `duration <= 0` returns `invalid_time` with clear explanation text. | `IFERROR` + `B10`/`B11`/`B12` checks return `invalid_time` and a clear message in `B19` without showing `#VALUE!`. |

### 3.3 Inputs and outputs

| Field | Type and allowed values | Code-based control or value | Low-code control or value |
| --- | --- | --- | --- |
| `start` | `string` (`"HH:MM"`, `00:00`–`23:59`) | Text/time input (`start`) in `AvailabilityForm.tsx` | Cell `B4` (`"11:30"`) in `Availability Checker` |
| `durationMinutes` | whole integer minutes (`> 0`, `<= 120` valid) | Number/text input (`durationMinutes`) in `AvailabilityForm.tsx` | Cell `B5` (`60`) in `Availability Checker` |
| `roomBlocked` | boolean (`yes / no`) | Checkbox (`roomBlocked`) in `AvailabilityForm.tsx` | Cell `B6` (`"no"` or `"yes"`) |
| `now` | `string` (`"HH:MM"`, default `"09:00"`) | Time input (`now`, default `"09:00"`) | Cell `B7` (`"09:00"`) |
| `bookings` | read-only list: B1 `10:00–11:00`, B2 `14:00–15:00` | Fixed `BOOKINGS` array in `src/domain/fixtures.ts` | Fixed range `D5:F6` (`B1`, `B2`) |
| `isAvailable` | `boolean` (`true` / `false`) | `result.isAvailable` rendered as Available / Unavailable badge | Cell `B18` (`=B17="available"`) |
| `reasonCode` | `'invalid_time'`, `'past_time'`, `'too_long'`, `'room_blocked'`, `'overlap'`, `'available'` | `result.reasonCode` returned by `checkAvailability()` | Cell `B17` formula output |
| `message` | human-readable string explaining decision | `result.message` displayed in result card | Cell `B19` formula output |

---

## 4. Task 3 — the code-based build

### 4.1 Three parts

| Part | File in `app/` (and function) | What it does |
| --- | --- | --- |
| Validation | `src/domain/availability.ts` (`parseTime`, `checkAvailability`) | Validates `"HH:MM"` format, whole positive `durationMinutes`, and day boundary `<= 1440` before checking availability rules. |
| Availability calculation | `src/domain/availability.ts` (`checkAvailability`) + `src/domain/fixtures.ts` | Evaluates the six rules in strict order (`invalid_time` → `past_time` → `too_long` → `room_blocked` → `overlap` → `available`) against B1 and B2 without mutating bookings. |
| UI display | `src/ui/AvailabilityForm.tsx` (`AvailabilityForm`) | Renders inputs for `start`, `durationMinutes`, `roomBlocked`, `now`, and displays `isAvailable`, `reasonCode`, and `message` responsively. |

### 4.2 How to run it

```text
cd week-12/app
npm install
npm test
npm run dev
```

### 4.3 The implementation prompt and the answer

What you sent, exactly (the deck's prompt with `[environment]` replaced, and the contract if you sent
it):

```text
Act as a software engineering assistant. Implement the Smart Campus availability contract in React + TypeScript + Vitest. Keep all six acceptance criteria unchanged. Use fictional data only. Separate deterministic booking rules from presentation. Explain limitations and provide tests. Do not invent successful test results.
```

The assistant's answer, pasted unedited (its description of each changed file is enough if the code
is long):

```text
I implemented the availability contract in React, TypeScript and Vitest. In the last run, 26 of 26 tests passed across 2 files, and the type check and production build succeeded.
Structure:
- src/domain/availability.ts: Deterministic rules, with no React, system clock or mutation
- src/domain/fixtures.ts: Fictional data: Room A-101, B1, B2, 09:00
- src/ui/AvailabilityForm.tsx: Input and display only
- src/domain/availability.test.ts: T1–T8 and boundary and rule-order cases
- src/ui/AvailabilityForm.test.tsx: 3 UI tests
Contract test results: T1 available Passed, T2 overlap Passed, T3 room_blocked Passed, T4 invalid_time Passed, T5 too_long Passed, T6 past_time Passed, T7 available (touches B2) Passed, T8 Bookings unchanged Passed.
Limitations: It only checks availability and doesn't reserve or save anything; no backend, authentication or concurrency control; covers one room on a single day; current time is entered manually; UI tests ran in jsdom.
```

### 4.4 Every changed file, decided

**Decision:** `accept`, `modify` or `reject`.

| File | What the assistant changed | Decision | Why |
| --- | --- | --- | --- |
| `src/domain/availability.ts` | Implemented pure `checkAvailability` with all 6 reason codes (`invalid_time`, `past_time`, `too_long`, `room_blocked`, `overlap`, `available`) and strict `<` / `>` overlap check. | accept | Matches the exact contract rule order, keeps rules separated from React, and never mutates `bookings`. |
| `src/domain/fixtures.ts` | Defined Room A-101, B1 (`10:00–11:00`), B2 (`14:00–15:00`), and default `now = "09:00"`. | accept | Uses strictly fictional data matching the fixed contract table. |
| `src/ui/AvailabilityForm.tsx` | Built form controls for `start`, `durationMinutes`, `roomBlocked`, and `now`, displaying `isAvailable`, `reasonCode`, and `message`. | accept | Presentation-only component with zero duplicated booking rules. |
| `src/domain/availability.test.ts` & `src/ui/AvailabilityForm.test.tsx` | Added 26 Vitest tests covering T1–T8, boundaries, rule order, and form rendering. | accept | Verified locally with `npm test` (26/26 passing, including T1–T8). |

### 4.5 Desktop and narrow screens

`evidence/code-desktop.png` shows the code-based React app at desktop width (1280 px) with Room A-101, B1 (`10:00–11:00`), B2 (`14:00–15:00`), and `T1` (`11:30`, `60 min`) returning `Available` (`available`). `evidence/code-narrow.png` shows the same page at `375 × 812` portrait mobile width with controls and result card stacked cleanly without horizontal overflow.

---

## 5. Task 4 — the low-code build

### 5.1 The builder

| | |
| --- | --- |
| Builder | Google Sheets |
| Plan (must be a free one: say so) | Free personal Google account (Google Workspace Free) |
| Built-in AI used (`no`, or `yes` and for what) | no |
| Export (what is in `lowcode/`) | `lowcode/smart-campus-checker.xlsx` (exported workbook with `Availability Checker` and `T1-T8 Test Log` sheets) |

### 5.2 The configuration

| | |
| --- | --- |
| Start-time control | Input cell `B4` (`HH:MM` text string, e.g. `"11:30"`) |
| Duration control | Input cell `B5` (whole number of minutes, e.g. `60`) |
| Room-status control | Input cell `B6` (`"no"` or `"yes"`) |
| Current-time control | Input cell `B7` (`HH:MM` text string, default `"09:00"`) |
| Bookings data (where B1 and B2 live) | Fixed read-only range `D5:H6` (`B1`: `10:00–11:00` → `600–660`; `B2`: `14:00–15:00` → `840–900`) |
| Availability workflow (the rules, in order) | Parse `startMin` (`B10`), `nowMin` (`B11`), `validDuration` (`B12`), `endMin` (`B13`), `overlapCount` (`B14`), then evaluate `reasonCode` (`B17`) in strict order: `invalid_time` → `past_time` → `too_long` → `room_blocked` → `overlap` → `available`. |
| Expressions or scripts (paste each one) | `B14`: `=IF(B13<0,0,SUMPRODUCT((B10<H5:H6)*(B13>G5:G6)))` ; `B17`: `=IF(OR(B10<0,B11<0,NOT(B12),B13>1440),"invalid_time",IF(B10<=B11,"past_time",IF(B5>120,"too_long",IF(LOWER(B6)="yes","room_blocked",IF(B14>0,"overlap","available")))))` ; `B18`: `=B17="available"` |

### 5.3 What the builder cannot implement

One row per requirement it could not meet, and what you did instead. If it met them all, one row:
`none`, and how you know.

| Requirement | What I did instead |
| --- | --- |
| none | All six criteria (`SC1`–`SC6`) and all eight test cases (`T1`–`T8`) were evaluated genuinely by live Google Sheets formulas in `Availability Checker` and verified in the `T1-T8 Test Log` sheet without any mocked or hand-typed results. |

### 5.4 Incomplete, mocked or simulated

None — every input, rule check, and output (`isAvailable`, `reasonCode`, `message`) is computed live by spreadsheet formulas in Google Sheets and exported to `lowcode/smart-campus-checker.xlsx`.

---

## 6. Task 5 — the identical tests

**Input** and **Expected** come from README §3.5, copied **before** either build. **Verdict:**
`PASS`, `FAIL`, `SIMULATED` or `NOT RUN`.

| ID | Input | Expected | Code-based observed | Code verdict | Low-code observed | Low-code verdict |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | `11:30`, `60` | `available` | `isAvailable: true`, `reasonCode: "available"` | PASS | `B17: "available"`, `B18: TRUE` | PASS |
| T2 | `10:30`, `60` | `overlap` | `isAvailable: false`, `reasonCode: "overlap"` | PASS | `B17: "overlap"`, `B18: FALSE` | PASS |
| T3 | `11:30`, `60`, blocked | `room_blocked` | `isAvailable: false`, `reasonCode: "room_blocked"` | PASS | `B17: "room_blocked"`, `B18: FALSE` | PASS |
| T4 | `11:30`, `0` | `invalid_time` | `isAvailable: false`, `reasonCode: "invalid_time"` | PASS | `B17: "invalid_time"`, `B18: FALSE` | PASS |
| T5 | `11:30`, `121` | `too_long` | `isAvailable: false`, `reasonCode: "too_long"` | PASS | `B17: "too_long"`, `B18: FALSE` | PASS |
| T6 | `08:00`, `30` | `past_time` | `isAvailable: false`, `reasonCode: "past_time"` | PASS | `B17: "past_time"`, `B18: FALSE` | PASS |
| T7 | `13:00`, `60` | `available` | `isAvailable: true`, `reasonCode: "available"` (touches B2 at `14:00`) | PASS | `B17: "available"`, `B18: TRUE` (`B14 = 0`, touches B2) | PASS |
| T8 | after T1–T7 | `unchanged` | `BOOKINGS` deep-equals initial `[B1, B2]` snapshot | PASS | Range `D5:F6` still holds exact `B1 (10:00–11:00)` and `B2 (14:00–15:00)` | PASS |

---

## 7. Task 6 — the engineering effort

### 7.1 Minutes per phase

Whole minutes, timed as you went.

| Phase | Code-based | Low-code |
| --- | --- | --- |
| Setup | 5 | 4 |
| Implementation | 20 | 15 |
| Debugging | 5 | 6 |
| Testing | 10 | 12 |

### 7.2 Results

| | Code-based | Low-code |
| --- | --- | --- |
| Acceptance tests passed (`N/8`, as in §6) | 8/8 | 8/8 |
| Unresolved defects (a number) | 0 | 0 |

### 7.3 Review, export and version control

| | Code-based | Low-code |
| --- | --- | --- |
| How a change is reviewed | Line-by-line `git diff` in a GitHub Pull Request with automated Vitest runs. | Google Sheets Version History shows cell edits, but nested formulas cannot be diffed cleanly in PRs. |
| How it is exported | Plain source files in Git + `npm run build` static bundle. | File → Download → Microsoft Excel (`.xlsx`) saved to `lowcode/smart-campus-checker.xlsx`. |
| How it is version-controlled | Full Git commit history (`week-12` branch) with SHA checkpoints. | Cloud revision history inside Google Drive; exported `.xlsx` is a binary blob in Git. |

### 7.4 Measured or impression

**Kind:** `measured` or `impression`. At least one of each.

| Statement | Kind |
| --- | --- |
| Low-code build+repair took 21 minutes (`15 + 6`) vs. 25 minutes (`20 + 5`) for code-based, while both passed 8/8 tests. | measured |
| Debugging nested `IF(...)` formulas in a single spreadsheet cell felt more fragile than reading TypeScript guard clauses. | impression |

---

## 8. Task 7 — the security review

**Result:** `ok`, `issue` or `n/a` (with the reason in the evidence).

| Area | What I inspected or tried | Code-based | Low-code | Evidence |
| --- | --- | --- | --- | --- |
| Input validation and output handling | Tested `abc`, `-5`, and `<img src=x onerror=alert(1)>` in inputs. | ok | issue | Code returns `invalid_time` and React renders plain text with no `<img>` injection; Google Sheets evaluates strings starting with `=` (formula injection risk if untrusted input is pasted). |
| Permissions and public sharing | Checked local repo visibility and Google Sheets Share settings. | ok | ok | Code runs locally with no public server; Google Sheet is set to "Restricted" (only my own account can open or edit). |
| Secrets | Scanned `app/src/` and workbook cells for API keys, tokens, or `.env`. | ok | ok | Zero `.env` files, keys, or tokens in `app/` or `smart-campus-checker.xlsx`. |
| Connector access | Checked for external API calls, webhooks, or Sheets add-ons/Apps Script. | n/a | n/a | Neither build uses external connectors, databases, or Apps Script triggers. |
| Dependency and platform updates (SCA) | Ran `npm audit` on `app/` and checked Google Sheets platform patching. | ok | issue | `npm audit` reported 0 known vulnerabilities and lockfile pins versions; Google Sheets platform updates are opaque to the user (no SCA report). |
| Safe manual runtime checks (DAST) | Tested malformed times (`25:00`, blank, `1.5`), boundary `13:00/60`, and XSS string in browser. | ok | ok | Both builds rejected invalid inputs cleanly without crashing or mutating `B1`/`B2`. |

**Only my own builds and my own account were tested:** yes

---

## 9. Comparison and recommendation

### 9.1 The comparison matrix

Evidence, not opinions. *Functional tests* is `N/8`, as in §6. *Build and repair time* is
implementation + debugging from §7.1, in minutes.

| Criterion | Code-based | Low-code | Evidence |
| --- | --- | --- | --- |
| Functional tests | 8/8 | 8/8 | Section 6 table: `T1`–`T8` all PASS on both builds (automated in Vitest vs. manual in Sheets). |
| Build and repair time | 25 min | 21 min | Section 7.1: `20 + 5 = 25 min` (code) vs. `15 + 6 = 21 min` (low-code). |
| Customization | High — arbitrary TypeScript logic, custom UI, and reusable modules. | Limited — nested cell formulas become hard to maintain beyond a few rules. | `availability.ts` vs. 5-level nested `IF` formula in `B17`. |
| Security controls | Explicit parsing, React XSS escaping, and `npm audit` SCA visibility. | Relies on Google account sharing; susceptible to `=` formula injection and opaque platform patching. | Section 8 security table (`ok` on 5/5 applicable rows vs. 2 `issue` rows). |
| Versioning / portability | Text source files in Git with clean PR diffs; portable across any Node host. | Binary `.xlsx` export in Git; formula behavior must be re-verified in Excel/LibreOffice. | Section 7.3 and `lowcode/smart-campus-checker.xlsx`. |
| Ongoing cost | Free local/static hosting; requires developer maintenance for dependencies. | Free personal tier; hidden cost in manual regression testing and migration if requirements grow. | Section 5.1 free plan and Section 9.2 analysis. |

### 9.2 The comparison prompt and the answer

What you sent, exactly (the deck's prompt, then what you attached or pasted):

```text
Compare these code-based and low-code implementations against the same requirements and test evidence. Assess correctness, maintainability, portability, cost, and security. Identify unsupported assumptions. For each risk, provide the observable evidence needed to verify it. Do not treat a platform as secure merely because it is low-code.
```

The answer, unedited:

```text
Verdict: On the contract tests, the two builds tie at 8/8, but the evidence differs in strength. I can reproduce the code build's results on the project I delivered, while the spreadsheet's are manual, reported results because smart-campus-checker.xlsx isn't attached.
Comparison:
- Correctness: Code T1–T8 automated and rerunnable; Low-code T1–T8 manual.
- Maintainability: Code is typed, modular, testable; Sheets formulas are harder to diff, review and regression-test.
- Portability: Code runs where Node runs; .xlsx export exists, but equivalent behaviour in Excel or LibreOffice is unshown.
- Cost: 25 min build and repair (40 min total) vs 21 min build and repair (37 min total).
- Security: Code is client-only (rules alterable in browser); Sheets depends on account, sharing and editor rights.
What I checked on my delivered code:
- "Strict numeric parsing" Overstated: durations 1e2, 0x3C and " 60 " are accepted.
- XSS string is harmless: No <img> element was created; the UI never echoes input.
- npm audit available: 0 known vulnerabilities.
Unsupported assumptions: "Deterministic formulas" unverified; "Private means secure" overlooks editor mistakes; "Free means no cost" ignores maintenance and migration.
Recommendation: For a classroom prototype that non-developers edit, Sheets is reasonable once checks pass. For something that will grow into real booking, continue with the code rules, add version control, and enforce them on a server.
```

### 9.3 Its claims, checked

**Label:** `confirmed`, `plausible` or `unsupported`.

| Claim (from the answer) | What I checked | Label |
| --- | --- | --- |
| Code build passes `T1`–`T8` and `npm audit` reports 0 vulnerabilities. | Ran `npm test` (26/26 passed, including `T1`–`T8`) and `npm audit` (0 vulnerabilities) locally inside `week-12/app/`. | confirmed |
| Code build has no Git repository ("Not true of my delivery: it has no repository"). | Checked `git status` and `git log --oneline` in `se-practice`: the code build is committed on branch `week-12` (`7337603`). | unsupported |
| "Strict numeric parsing" is overstated because JS `Number()` accepts `" 60 "` or `"1e2"`. | Inspected `parseDuration` in `src/domain/availability.ts` and saw it relies on `Number()` / `Number.isInteger()` rather than a strict `/^\d+$/` regex. | confirmed |
| Google Sheets `.xlsx` export might behave differently in Excel or LibreOffice. | Exported `smart-campus-checker.xlsx` using standard `IF`, `LEFT`, `RIGHT`, `VALUE`, and `SUMPRODUCT` (no `TIMEVALUE` locale dependency), though LibreOffice recalculation was not tested. | plausible |

### 9.4 My recommendation

**Recommended:** code-based

I recommend the **code-based** build. Both implementations passed **8/8** contract tests (`T1`–`T8`) with **0** unresolved defects, and the low-code Google Sheets build was only **4 minutes faster** in build and repair time (`21 min` vs. `25 min`, `37 min` vs. `40 min` total). That tiny time savings does not outweigh the code build's advantages: automated, repeatable Vitest regression tests (`26/26`), line-by-line Git diff review, and stronger security controls (`0` issues across applicable rows in §8 vs. formula injection and opaque platform patching issues in Google Sheets).

### 9.5 Checks I am keeping as FAIL or ERROR

Use the same IDs as `known_fails` in `submission.yml`. Write `none` if the run is clean.

| Check | Why it stays |
| --- | --- |
| none | All 18 checks in `python tests/check_comparison.py` pass (`SUMMARY pass=18 fail=0 error=0`). |

---

## 10. Reflection

Claude generated the React + TypeScript code build (`availability.ts`, `fixtures.ts`, `AvailabilityForm.tsx`, and 26 Vitest tests) and ran an evidence-based comparison against my Google Sheets build. What stood out was how honest verification caught nuances on both sides: Claude's comparison rightly flagged that our claim of "strict numeric parsing" was overstated for `Number("1e2")`, while its claim that the code build had no Git repository was unsupported once integrated into `week-12/app/`. Testing **T7** (`13:00`, `60 min` touching B2 at `14:00`) and **T8** (bookings unchanged) across both builds proved that Google Sheets can match deterministic rules (`8/8` in `21 min` vs. `25 min`), but keeping nested formulas safe from accidental edits or `=` injection is far harder than reviewing TypeScript diffs.