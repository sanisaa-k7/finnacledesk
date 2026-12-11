# Module 5 Audit Trail

## Start, 2026-12-11T10:11:55Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject links (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing files (links.py, approvals.py, approval_pages.py, tests/test_module5.py, and the checklist).
**Decision:** Starting Module 5. Moving to Requirements stage.

## Requirements, 2026-12-11T10:22:37Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote requirements.md with the goal, four functional requirements (FR1-FR4), three guardrails (G1-G3), and scope.
**Decision:** Requirements ready for approval.

## Requirements Approval, 2026-12-11T10:31:48Z
**Student said:** "APPROVE AND CONTINUE"
**Done:** Requirements approved. Moving to Execution Plan.
**Decision:** Starting Execution Plan stage.

## Execution Plan, 2026-12-11T10:31:48Z
**Student said:** (continuing from approval)
**Done:** Wrote execution-plan.md with the four functions in implementation order, tests to run, and what will not be done.
**Decision:** Execution plan ready for approval.

## Execution Plan Approval, 2026-12-11T10:36:29Z
**Student said:** "APPROVE AND CONTINUE"
**Done:** Execution plan approved. Moving to Code Generation Plan.
**Decision:** Starting Code Generation Plan stage.

## Code Generation Plan, 2026-12-11T10:36:29Z
**Student said:** (continuing from approval)
**Done:** Wrote code generation plan with 9 steps: imports, four function implementations with detailed substeps, and three test stages.
**Decision:** Code generation plan ready for approval.

## Code Generation Plan Approval, 2026-12-11T10:39:07Z
**Student said:** "APPROVE AND CONTINUE"
**Done:** Code generation plan approved. Starting implementation.
**Decision:** Beginning code implementation and test run.
