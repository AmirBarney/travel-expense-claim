---
name: travel-expense-claim
description: Process Alderbridge Consulting travel claims from retained native sources into sealed, source-bound batch snapshots, a repair queue, reconciliation report, and replay verification. Use when a user asks to capture, process, reconcile, correct, cancel, replay, or hand off a travel reimbursement run.
---

# Travel expense claim

This skill prepares traceable work for Alderbridge Consulting. It consumes the five native source locations supplied by the stakeholder, preserves arrival order, and writes immutable batch snapshots. It does not approve claims, invent policy exceptions, send payment requests, book travel, or move money.

## Inputs and invocation

Use the CLI in `claim_tool.py` from the repository root:

```sh
python skills/travel-expense-claim/claim_tool.py capture --run-id <run-id>
python skills/travel-expense-claim/claim_tool.py process --run-id <run-id> --source-dir <retained-source-dir>
python skills/travel-expense-claim/claim_tool.py process --run-id <run-id> --source-dir <prior-retained-source-dir> --offline-replay
python skills/travel-expense-claim/claim_tool.py verify artifacts/runs/<run-id>
```

`capture` attempts all five native locations through a supported HTTP/browser route and records unavailable portions. A labelled offline replay may reuse an earlier retained source directory, but must not claim fresh access. `process` refuses to overwrite an existing sealed run.

## Processing contract

- Bind every read source byte to `sources.json` with URL, locator, observed time, version, SHA-256 and retained relative path.
- Keep each arrival batch as a complete snapshot; later corrections do not rewrite earlier snapshots.
- Parse and evaluate every expense line in a claim revision independently; aggregate only after line evidence, caps, FX, exclusions and exceptions have been resolved.
- Treat employee, trip, permit, approval, exception, cancellation confirmation and Finance outcome as human-owned facts. Only supplied decision and Finance batches may change state.
- Convert money to integer EUR cents with Decimal half-up rounding. Preserve unknown amounts as null; never use zero for an unknown amount.
- Keep Finance activity IDs in `admitted_event_ids`; keep cancellation activity IDs only inside cancellation records.
- Create one repair item per subject and missing fact. A partial evidence response updates that item, but the claim remains held until every linked item is closed.
- Reconcile settled transfers minus linked confirmed refunds. An accepted or dispatched request is not a payment. Corrections after dispatch require Finance disposition before closure.
- Match Finance reconciliation to both the claim obligation and its registered payee; a mismatched payee remains an owned Finance issue and is not counted as paid.
- Apply the supplied calendar-month filing deadline, destination/category caps and Finance FX rates; preserve a recorded exception rather than silently widening a cap or deadline.
- Validate each decision against the People authority register, support combined role decisions, distinguish approve/return/reject, and require director approval only when the current obligation is strictly above EUR 1,000.
- Reconcile accepted, failed, retry-authorized, cancellation-requested, cancelled, refund and resolution Finance events without treating failed or accepted activity as settled. A confirmed cancellation with no claim remains no-financial-effect; a claim-affecting cancellation needs matching Finance disposition.
- Calculate available budget as allocation minus net settled expenditure minus remaining commitments; commitments already include their settled portion. Match Finance events by case-sensitive request/claim/payee identifiers, exact EUR currency and integer-cent amounts with no tolerance.
- Treat duplicate obligations as held when employee, trip, cost, currency and gross amount repeat across submissions. Material corrections invalidate dependent reviews; reductions to settled costs require a linked Finance refund or adjustment and reapproval by every affected authority. Recorded exceptions require a scoped Finance resolution for the claim and cost version.

## Outputs and handoff

Each run writes `sources.json`, `batches/batch-*.json`, `claims.csv`, `repair_queue.json`, and `report.md` under `artifacts/runs/<run-id>/`. The public snapshot shape is validated against `snapshot.schema.json` plus cross-record checks for predecessor bindings, source bindings and cancellation issue references.

The report names the owner, missing fact, next action and source/run reference for unresolved work. Cancellations without claims remain cancellation processes; the skill does not manufacture claim rows. Missing privacy access, redaction or retention governance is reported as an owned governance issue rather than guessed.

## Retry and failure behavior

Network or source failures are retained as unavailable evidence and reported with affected scope. Corrupt or incomplete source packages fail closed before snapshots are emitted. Validation failures stop the run. A retry uses a new run ID and an explicit source basis; it never overwrites a sealed run.

