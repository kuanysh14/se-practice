# AI Usage Disclosure — SIS #05

Required by the course academic policy (Generative AI use level **D — AI-integrated**).
You are responsible for the accuracy, testing and integrity of everything you submit,
including anything an AI tool produced.

| Tool | Exact model / plan | Used for | Which files it touched |
| --- | --- | --- |---|
| Claude | Claude Sonnet 5.5 | read-only risk review (Task 4) | none, "do not modify files" |
| Gemini | Gemini 4 Neon | baseline project scaffolding, `AGENTS.md` draft, Strategy pattern refactor, and `R1`/`R2` mitigation tests | `project/README.md`, `project/splitter.py`, `project/cli.py`, `project/AGENTS.md`, `project/tests/test_splitter.py` (all reviewed and applied locally) |
| Gemini | Gemini 4 Neon | structuring `report.md` | `report.md` |

**The risk review ran in a mode where the assistant could not modify files, and `git status` showed
no change afterwards:** yes

**Every finding in report.md §5.2 was labelled after I opened the file or ran the command myself:** yes

**Every change to `project/` was reviewed by me as a diff before I accepted it:** yes

**`AGENTS.md`: the assistant loaded it by itself / I pasted it / I did not use it with an assistant:**
I pasted it, Claude and Gemini do not have automatic access to my local repository filesystem, so I pasted relevant excerpts into the chat when needed.

**The weaknesses, the labels, the scores, the decisions and the reflection are my own judgement,
written by me:** yes

**Every output in report.md was pasted from a real run, unedited:** yes

**No real credentials, confidential data or personal data are anywhere in `sis-05/`:** yes

**Anything I accepted from the AI without fully understanding it:**
None, I reviewed every line of `splitter.py`, `cli.py`, `AGENTS.md`, and `tests/test_splitter.py`, verified the failing-first tests, and ran all local checks myself.

Signed: Olzhabay Kuanysh
Date: 2026-12-06
