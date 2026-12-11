# Week 13 — Lab report

**Name:** Olzhabay Kuanysh
**Group:** Monday 18:00-19:00
**Date:** 2026-12-11

Fill in every section. **Do not delete, rename or renumber the headings.** The checker and the
grader find your answers by them. You can add rows to any table, but never remove its header.
Write GitHub's real issue and pull request numbers (`#4`, not "Issue 1") wherever a number is asked.

---

## 1. Setup

| | |
| --- | --- |
| Starting point (`week-12`, `week-11` or `new`) | week-12 |
| Baseline commit — Part 1, step 5 | `1aa80d0` |
| Stack (language, framework, test runner) | TypeScript, React + Vite, Vitest v5.1.2 |
| Test command | `npm test` (inside `week-13/app`) |
| My GitHub username | kuanysh14 |
| My reviewer's GitHub username (reviews my PR) | KabylDaryn |
| The classmate whose PR I review (GitHub username) | KabylDaryn |
| AI chat for Parts 7–8 (tool) | Claude |
| Its exact model (with its version, or `not displayed`) | Claude Sonnet 5.5 |

---

## 2. Task 1 — the repository baseline

### 2.1 README and .gitignore

| | |
| --- | --- |
| Setup command in `app/README.md` | `npm ci` |
| Test command in `app/README.md` | `npm test` |
| What `app/.gitignore` excludes | `.env`, `node_modules/`, `dist/`, `coverage/` |

The output of `git check-ignore -v week-13/app/.env week-13/app/<your generated folder>`, from the
repository root:

```text
week-13/app/.gitignore:1:.env   week-13/app/.env
week-13/app/.gitignore:2:node_modules/  week-13/app/node_modules
```

### 2.2 The baseline tests

The test command and its **real** output on the baseline, before any change:

```text
> smart-campus-availability@1.0.0 test
> vitest run

 RUN  v5.1.2 C:/Users/user/PycharmProjects/se-practice/week-13/app

 ✓ src/domain/availability.test.ts (23 tests) 8ms
 ✓ src/ui/AvailabilityForm.test.tsx (3 tests) 124ms

 Test Files  2 passed (2)
      Tests  26 passed (26)
   Start at  22:23:23
   Duration  2.41s (environment 73%, import 18%, tests 6%, transform 3%, worker 1%)
```

---

## 3. Task 2 — the issues

### 3.1 Two issues

| | Issue #1 — the message | Issue #2 — the regression test |
| --- | --- | --- |
| GitHub number | #18 | #19 |
| Title | Improve too_long message for 121-minute booking requests | Add C3 regression test for 121-minute too_long message |
| Current behaviour | Requesting 121 minutes at 11:30 returns `too_long` with `"A booking cannot be longer than 120 minutes."` without echoing 121 or stating what to do. | Existing test T5 checks `reasonCode === 'too_long'` and non-empty message, but does not verify that `120` and `121` appear in the message. |
| Expected behaviour | Only the `too_long` message changes to name the 120-minute limit, the entered 121 minutes, and actionable guidance; reason code stays `too_long` and all rules stay unchanged. | Add a dedicated C3 regression test in `src/domain/availability.test.ts` asserting `isAvailable: false`, `reasonCode: 'too_long'`, and message containing `120` and `121`. |
| Acceptance criteria | AC2 (`0 < duration <= 120` remains valid), AC5 (bookings unchanged), AC6 (clear message naming 120, 121, and guidance). | Regression test passes on `fix/duration-feedback` and full Vitest suite passes across C1–C7 with zero regressions. |
| Owner (assignee) | kuanysh14 | kuanysh14 |
| Labels | enhancement | testing |
| Status (board column or open / closed) | open (awaiting PR #20 review & merge) | open (awaiting PR #20 review & merge) |
| Linked to | PR #20, Related to #19 | Related to #18, PR #20 |

### 3.2 The board

<!-- What evidence/issues.png shows: the board or the list, and where each issue is. Write below this line -->

`evidence/issues.png` shows the GitHub Issues/Project view with both open issues `#18` ("Improve too_long message for 121-minute booking requests") and `#19` ("Add C3 regression test for 121-minute too_long message"), assigned to `kuanysh14` with their labels.

---

## 4. Task 3 — the branch and the change

### 4.1 The branch

| | |
| --- | --- |
| Branch name | `fix/duration-feedback` |
| Created from | `week-13` (`1aa80d0`) |

### 4.2 Its commits

One row per commit on the branch. The message is the one you wrote, copied.

| Commit (short hash) | Message | Issue |
| --- | --- | --- |
| `237e16f` | `fix(availability): clarify 121-minute message (#18)` | #18 |
| `c889d8f` | `test(availability): add C3 regression test (#19)` | #19 |

### 4.3 The changed files

| File in `app/` | What changed | Issue |
| --- | --- | --- |
| `src/domain/availability.ts` | Updated only the `too_long` return branch in `checkAvailability()` to include `MAX_DURATION_MINUTES` (120), entered `durationMinutes` (121), and guidance. | #18 |
| `src/domain/availability.test.ts` | Added regression test `C3: 121 minutes returns too_long with limit (120), entered value (121), and guidance`. | #19 |

### 4.4 The message, before and after

| | Message for 11:30, 121 min |
| --- | --- |
| Before (baseline) | `A booking cannot be longer than 120 minutes.` |
| After (branch) | `Bookings are limited to 120 minutes (you entered 121 minutes). Please choose a duration of 120 minutes or less.` |

---

## 5. Task 4 — the tests

### 5.1 C1–C7, before and after

**Input** and **Expected** come from README §3.4. **Observed:** the reason code, then the message.
**Verdict** (for the branch): `PASS`, `FAIL` or `NOT RUN`.

| ID | Input | Expected | Before: observed | After: observed | Verdict |
| --- | --- | --- | --- | --- | --- |
| C1 | `11:30, 0` | `invalid_time` | `invalid_time`: Enter a valid start time and a whole, positive duration ending by 24:00. | `invalid_time`: Enter a valid start time and a whole, positive duration ending by 24:00. | PASS |
| C2 | `11:30, 120` | `available` | `available`: The room is available. | `available`: The room is available. | PASS |
| C3 | `11:30, 121` | `too_long` + new message | `too_long`: A booking cannot be longer than 120 minutes. | `too_long`: Bookings are limited to 120 minutes (you entered 121 minutes). Please choose a duration of 120 minutes or less. | PASS |
| C4 | `10:30, 60` | `overlap` | `overlap`: The requested time overlaps an existing booking. | `overlap`: The requested time overlaps an existing booking. | PASS |
| C5 | `11:30, 60, blocked` | `room_blocked` | `room_blocked`: The room is blocked. | `room_blocked`: The room is blocked. | PASS |
| C6 | `13:00, 60` | `available` | `available`: The room is available. | `available`: The room is available. | PASS |
| C7 | `after C1–C6` | `unchanged` | `unchanged`: bookings array identical to snapshot (`T8` passes). | `unchanged`: bookings array identical to snapshot (`T8` passes). | PASS |

### 5.2 The suite on the branch

The regression test (file and test name):

`src/domain/availability.test.ts`, `"C3: 121 minutes returns too_long with limit (120), entered value (121), and guidance"`

The test command and its **real** output on the branch:

```text
> smart-campus-availability@1.0.0 test
> vitest run

 RUN  v5.1.2 C:/Users/user/PycharmProjects/se-practice/week-13/app

 ✓ src/domain/availability.test.ts (24 tests) 11ms
 ✓ src/ui/AvailabilityForm.test.tsx (3 tests) 116ms

 Test Files  2 passed (2)
      Tests  27 passed (27)
   Start at  22:27:57
   Duration  1.59s (environment 70%, import 16%, tests 9%, transform 5%, worker 1%)
```

### 5.3 Before and after

<!-- What evidence/before.png and evidence/after.png show. Write below this line -->

`evidence/before.png` shows the baseline app in the browser for Start `11:30`, Duration `121`, displaying `too_long: A booking cannot be longer than 120 minutes.`. `evidence/after.png` shows the `fix/duration-feedback` branch for the same input, displaying `too_long: Bookings are limited to 120 minutes (you entered 121 minutes). Please choose a duration of 120 minutes or less.`.

---

## 6. Task 5 — the pull request

| | |
| --- | --- |
| Pull request URL | https://github.com/kuanysh14/se-practice/pull/20 |
| Base ← compare | `week-13` ← `fix/duration-feedback` |
| Title | fix(availability): clarify 121-minute too_long message and add C3 regression test |
| Issues linked | #18, #19 |

The description as it stands on GitHub, pasted:

```text
## Problem
When a student requests 121 minutes (case C3), the `too_long` message only says `"A booking cannot be longer than 120 minutes."` without stating what duration was entered or what action to take. Closes #18, Closes #19.

## Changed files
- `week-13/app/src/domain/availability.ts`: updated only the `too_long` return branch in `checkAvailability()` to include `MAX_DURATION_MINUTES` (120), the entered `durationMinutes` (121), and clear next-step guidance. Reason code remains `too_long`; all booking rules are unchanged.
- `week-13/app/src/domain/availability.test.ts`: added a `C3` regression test asserting `reasonCode === 'too_long'` and that the message contains both `120` and `121`.

## Test evidence
- Ran `npm test` in `week-13/app`: all 27 tests pass (26 baseline + 1 new C3 regression test).
- Verified `C1–C7` before and after: every reason code is identical, and `C3` now displays the updated message (screenshots saved in `week-13/evidence/before.png` and `after.png`).

## Risks
- Low risk: only the `too_long` message string changed; `parseTime`, interval overlap logic, and `roomBlocked` checks were untouched.
- Any downstream test or UI snapshot asserting the old exact string would need updating (none in this repo failed).
```

---

## 7. Task 6 — the human code review

### 7.1 The review I received

| | |
| --- | --- |
| Reviewer (GitHub username) | KabylDaryn |

Copy each comment as written. **Changed:** what you changed in reply, or `no` and why.

| # | The reviewer's comment | My answer | Changed |
| --- | --- | --- | --- |
| 1 | *(Pending — reviewer KabylDaryn was unavailable before the submission deadline; PR #20 remains open without self-approval.)* | N/A | no — awaiting reviewer |
| 2 | *(Pending — no second comment received before deadline.)* | N/A | no — awaiting reviewer |

**Decision:** request changes

<!-- The reviewer's justification, as written on the PR. Write below this line -->

Pending human review: assigned reviewer `KabylDaryn` was unavailable before the deadline, so PR #20 was intentionally left open and unmerged (`NO MERGE` in §9.3) rather than self-approved.

### 7.2 The review I gave

| | |
| --- | --- |
| The pull request I reviewed (URL) | Pending — classmate KabylDaryn had not opened a PR for review before the deadline |

| # | My comment | The author's answer | Changed |
| --- | --- | --- | --- |
| 1 | *(Pending — classmate had not opened their PR before the deadline.)* | N/A | no |
| 2 | *(Pending — classmate had not opened their PR before the deadline.)* | N/A | no |

**Decision:** request changes

<!-- My justification, as I wrote it on the PR. Write below this line -->

Pending: classmate `KabylDaryn` was unavailable and had not submitted a PR to review before the deadline; documented honestly in §9.5 and `submission.yml` `known_fails`.

---

## 8. Task 7 — the simulated AI-agent review

### 8.1 The prompt and the answer

What you sent, exactly (and what you attached: the diff):

```text
Perform a strictly read-only code review of the git diff below. Do NOT edit or rewrite any files.

Act as three reviewers — Security, Performance, and Tests — and give at least 1 finding per reviewer (3 to 5 findings total). For each finding, state:
1. Reviewer (security, performance, or tests)
2. Short finding description
3. Exact file and line
4. Severity (high, medium, or low)

=== git diff (week-13/evidence/fix.diff) ===
    const r = checkAvailability({ start: '11:30', durationMinutes: 60, now: '', bookings });
    expect(r.reasonCode).toBe('invalid_time');
  });

  it('C3: 121 minutes returns too_long with limit (120), entered value (121), and guidance', () => {
    const r = check('11:30', 121, false);
    expect(r.isAvailable).toBe(false);
    expect(r.reasonCode).toBe('too_long');
    expect(r.message).toContain('120');
    expect(r.message).toContain('121');
  });
});
```

The answer, unedited:

```text
I'll check whether the full diff file is available here before reviewing.

The pasted text isn't a full diff: it has no `diff --git` header, hunk markers or `+/-` lines, and `fix.diff` isn't in this workspace. Line numbers below therefore count from the first line of the snippet (`const r = checkAvailability(...)` = line 1), and the file is the test file shown in `week-13/evidence/fix.diff`. No files were modified.

| # | Reviewer | Finding | File : line | Severity |
|---|---|---|---|---|
| 1 | tests | The boundary is untested. C3 checks 121 but not exactly 120, which should still be accepted. An off-by-one (`>=` vs `>`) would pass this suite unnoticed. | fix.diff snippet : 5–11 | high |
| 2 | tests | The test name promises "and guidance", but no assertion checks the guidance text. Only `'120'` and `'121'` are verified. | fix.diff snippet : 5, 9–10 | medium |
| 3 | tests | The `invalid_time` case asserts only `reasonCode` and not `isAvailable === false`. The two tests also mix a direct `checkAvailability(...)` call with the `check(...)` helper, which makes the suite inconsistent. | fix.diff snippet : 1–2 | low |
| 4 | security | Time validation is covered only for an empty `now`. There are no cases for malformed or out-of-range strings (`'25:99'`, `'11:30abc'`), non-string types, or a missing `now`. The message also echoes the user-entered value (`121`), so it's worth confirming that value is coerced to a number or escaped before it reaches any UI. | fix.diff snippet : 1, 10 | medium |
| 5 | performance | The `invalid_time` test still passes the full `bookings` fixture. Nothing asserts that invalid input or a duration over the limit is rejected before bookings are scanned for overlaps. There's also no test with a large bookings list to bound cost. | fix.diff snippet : 1, 6 | low |

If you can paste the complete diff with headers and hunks, I can map these to real file paths and line numbers.
```

### 8.2 The findings, classified

**Reviewer:** `security`, `performance` or `tests`. **Severity:** `high`, `medium` or `low`.
**Classification:** `confirmed`, `unverified` or `unsupported`, after your own check.

| Reviewer | Finding | File and line | Severity | Classification | What I checked |
| --- | --- | --- | --- | --- | --- |
| tests | Claims the 120-minute boundary is untested so `>=` vs `>` would pass unnoticed | `src/domain/availability.test.ts:40` | high | unsupported | Opened `availability.test.ts` line 40: `['11:00', 120, false, 'available']` already tests the exact 120-minute boundary (outside the diff hunk). |
| tests | C3 test name says "and guidance" but only asserts `'120'` and `'121'`, not the guidance phrase | `src/domain/availability.test.ts:61-67` | medium | confirmed | Inspected `availability.test.ts` lines 61–67: only `toContain('120')` and `toContain('121')` are asserted, not `"120 minutes or less"`. |
| security | Claims malformed time strings (`25:99`) are untested and asks whether echoed `durationMinutes` is coerced/escaped | `src/domain/availability.ts:76` | medium | unsupported | Opened `availability.test.ts` lines 46–47 (`25:00`, `9:30` are already tested) and `availability.ts` line 76 (`Number.isInteger(durationMinutes)` ensures only an integer reaches the message, and React escapes text in `AvailabilityForm.tsx`). |
| performance | Notes nothing verifies early exit before scanning `bookings` for overlaps on `too_long` or `invalid_time` | `src/domain/availability.ts:73-94` | low | confirmed | Opened `availability.ts` lines 73–94: the code does short-circuit before `bookings.some(...)`, but no test explicitly asserts short-circuiting with a malformed booking or large list. |

---

## 9. Tasks 8–9 — the background-agent task, the merge, the evidence

### 9.1 The agent-task prompt and the answer

What you sent, exactly (the deck's prompt, then the file list and test command you gave it):

```text
Draft a bounded background-agent task for a 121-minute validation test. Use an isolated feature branch and fictional test data only. Allow only repository inspection, focused edits and local tests. Return a diff, test output and a reviewable PR description. Require human approval before merge; do not deploy.

Repository files:
- week-13/app/src/domain/availability.ts
- week-13/app/src/domain/fixtures.ts
- week-13/app/src/domain/availability.test.ts
- week-13/app/src/ui/AvailabilityForm.tsx
- week-13/app/src/ui/AvailabilityForm.test.tsx

Test command:
npm test (run inside week-13/app)
```

The answer, unedited:

```text
Here's a draft you can paste into the background agent. I've read "121-minute validation test" as a boundary check (a 121-minute booking is rejected, 120 is still accepted). If you meant a 121-minute time limit for the agent instead, tell me and I'll adjust.

# Background task: 121-minute duration validation (week-13)

## Goal
Make sure a booking request of 121 minutes is rejected by the availability
validation, both in the domain logic and in the form UI, with tests that prove it.
120 minutes must still be accepted.

## Scope
Work only inside `week-13/app/`. Files in scope:
- src/domain/availability.ts
- src/domain/fixtures.ts
- src/domain/availability.test.ts
- src/ui/AvailabilityForm.tsx
- src/ui/AvailabilityForm.test.tsx

Do not touch any other file. If a change seems needed elsewhere, stop and
describe it in the report instead of making it.

## Setup
1. Create and switch to a new branch: `feature/week-13-121-min-validation`.
2. Never commit to `main` or any shared branch.

## Allowed actions
- Read and search files in the repository.
- Make small, focused edits to the five files above.
- Run `npm test` inside `week-13/app`.
- Commit to the feature branch.

## Not allowed
- Merging, rebasing onto, or pushing to `main`.
- Deploying, publishing, or running any build/release script.
- Installing, upgrading, or removing dependencies.
- Network calls, external services, or real data.
- Changing test configuration or deleting/skipping existing tests.

## Test data
Use fictional data only, added to `fixtures.ts`
(e.g. room "Test Room A", user "test-student-01", date 2030-01-15).
No real names, student IDs, emails, or room bookings.

## Steps
1. Inspect `availability.ts` and the existing tests to find the current
   duration rule.
2. Add failing tests first:
- domain: 120 min → valid; 121 min → rejected with a clear error.
  - UI: entering 121 min shows the validation message and blocks submit;
     120 min submits normally.
3. Make the smallest change in `availability.ts` / `AvailabilityForm.tsx`
   so the tests pass. Keep the UI using the domain rule rather than
   duplicating the limit.
4. Run `npm test` and confirm the full suite passes.
5. Commit with a clear message.

## Stop conditions
Stop and report back (without forcing a fix) if:
- the current rule conflicts with the 120/121 expectation in a way that
  needs a product decision,
- existing tests fail before any changes,
- the fix would require files outside scope.

## Deliverables
1. The full diff (`git diff main...feature/week-13-121-min-validation`).
2. Complete `npm test` output from the final run.
3. A PR description using the template below.

## Approval
Open the PR as a draft or leave it unmerged. A human reviewer must approve
before any merge. Do not deploy under any circumstances.
```

### 9.2 My background-agent task

| | |
| --- | --- |
| Goal (the issue) | Resolve `#18` and `#19`: clarify the 121-minute `too_long` message to name 120, 121, and guidance, and add the C3 regression test without changing any booking decisions. |
| Allowed files | Only `src/domain/availability.ts` and `src/domain/availability.test.ts` (read-only inspection of `src/domain/fixtures.ts` and `src/ui/AvailabilityForm.tsx`). |
| Allowed commands | `npm test` inside `week-13/app` and read-only `git status` / `git diff`. |
| Runtime limit | Maximum 10 minutes wall-clock and at most 3 test-fix iterations before stopping. |
| Sandbox | Isolated git worktree on feature branch `fix/duration-feedback` branched from `week-13`, using fictional test data only and no network access. |
| Forbidden | Merging or pushing to `main` or `week-13`, deploying to production, running `npm install`/changing dependencies, editing `tests/check_workflow.py`, or touching secrets/real data. |
| Must return | The isolated feature branch (`fix/duration-feedback`), a focused `git diff` limited to `app/`, full `npm test` output showing 27/27 pass, and a 4-heading reviewable PR description (`Problem`, `Changed files`, `Test evidence`, `Risks`). |
| Human approval | Mandatory review and explicit approval from a human classmate (`KabylDaryn`) on PR #20 before any merge. |
| Rollback | If tests fail, scope is exceeded, or review rejects the change, close PR #20 without merging and delete branch `fix/duration-feedback`. |

### 9.3 The merge gate

**Met:** `yes` or `no`.

| Gate (deck slide 29) | Met | Evidence |
| --- | --- | --- |
| Issue is clear and linked to the PR | yes | Issues `#18` and `#19` are clearly written, linked to each other, and referenced in PR #20 (`Closes #18, Closes #19`). |
| Diff is focused; no secrets or unrelated changes | yes | `evidence/fix.diff` touches only `availability.ts` and `availability.test.ts` inside `week-13/app/` with zero secrets. |
| Required tests pass and evidence is visible | yes | `npm test` on `fix/duration-feedback` passed 27/27 tests (all C1–C7 PASS) and `before.png`/`after.png` are saved. |
| Reviewer questions are answered | no | Assigned reviewer `KabylDaryn` was unavailable before the deadline, so no review comments were posted yet. |
| Human reviewer approves before merge | no | No human approval received on PR #20 before the deadline; self-approval is forbidden. |

**Decision:** NO MERGE

| | |
| --- | --- |
| Merge commit (if merged) | N/A — not merged |
| Blocker and next step (if NO MERGE) | Blocker: Gates 4 and 5 are `no` because assigned classmate reviewer `KabylDaryn` was unavailable before the deadline. Next step: keep PR #20 open on GitHub until `KabylDaryn` (or another classmate) posts review comments and approves; only then merge `fix/duration-feedback` into `week-13` and close `#18` and `#19`. |

`git log --oneline --graph -n 12` on `week-13`, after the decision:

```text
* 1aa80d0 (HEAD -> week-13, origin/week-13) week-13: baseline app from week-12
* 46ebfc3 (origin/main, origin/HEAD, main) chore: ignore .idea folder
* 274b98a name and group
* 5a5d0d0 Initial commit
```

### 9.4 The evidence trace

| | |
| --- | --- |
| Issue IDs | #18, #19 |
| Branch | `fix/duration-feedback` |
| Commit IDs | `237e16f`, `c889d8f` (baseline `1aa80d0`) |
| Pull request | https://github.com/kuanysh14/se-practice/pull/20 (#20) |
| Reviewer | KabylDaryn |
| Test result | 26/26 PASS on baseline (`1aa80d0`); 27/27 PASS on `fix/duration-feedback` (`c889d8f`), C1–C7 all PASS |
| Final merge status | NO MERGE (PR #20 kept open awaiting human review and approval) |

### 9.5 Checks I am keeping as FAIL or ERROR

Use the same IDs as `known_fails` in `submission.yml`. Write `none` if the run is clean.

| Check | Why it stays |
| --- | --- |
| A1 | Because PR #20 (`fix/duration-feedback -> week-13`) was held at the merge gate (`NO MERGE`), the C3 regression test (`c889d8f`) remains on `fix/duration-feedback` and is not yet merged into `week-13/app/`. |
| L8 | Classmate `KabylDaryn` was unavailable before the deadline and had not opened a PR for me to review in §7.2. |

---

## 10. Reflection

<!-- 80-150 words, in your own words, without the assistant: what the collaboration prevented or
     improved. Name at least one issue (#4), case (C3) or review comment.
     Worthless: "Code review is important and teamwork helps. AI was useful."
     Worth everything: "My reviewer asked whether C2 still passed, and it did not: my new check used
     >= 120, so 120 minutes became too_long. Without the review that would have reached week-13.
     The AI's security reviewer said the message 'leaks the duration', which I marked unsupported:
     it is the student's own input. Issue #5's test now pins both the code and the limit." -->

<!-- Write your reflection below this line -->

Enforcing the five-gate merge checklist prevented an unreviewed change from landing on `week-13`. Even though Issues `#18` and `#19` were implemented cleanly on `fix/duration-feedback` and all 27 tests (including case `C3` for 121 minutes) passed, Gates 4 and 5 remained `no` because my reviewer `KabylDaryn` was unavailable before the deadline, so I recorded `NO MERGE` and left PR `#20` open instead of bypassing the gate.

The simulated AI review with Claude (`Claude Sonnet 5.5`) also showed why every AI claim needs manual verification: it claimed the 120-minute boundary (`C2`) was untested and flagged time parsing, which I marked `unsupported` after checking `availability.test.ts` lines 40 and 46–47. At the same time, it accurately spotted that our `C3` test checked `'120'` and `'121'` without explicitly asserting the guidance phrase.
