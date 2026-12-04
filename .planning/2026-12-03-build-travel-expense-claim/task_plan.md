# Task Plan: Build Alderbridge travel expense claim skill

## Goal
Implement a reusable, source-bound travel reimbursement Agent Skill with sealed batch snapshots, repair queue, reports, replay, and verification for Alderbridge Consulting.

## Next Step
Review the final diff and decide whether to commit/push the interview-backed adjustment pass.

## Current Phase
Phase 6

## Phases

### Phase 1: Requirements & Discovery
- [x] Understand user intent
- [x] Identify constraints
- [x] Document in findings.md
- **Status:** complete

### Phase 2: Planning & Structure
- [x] Define approach
- [x] Create project structure
- **Status:** complete

### Phase 3: Implementation
- [x] Execute the plan
- [x] Write to files before executing
- **Status:** complete

### Phase 4: Testing & Verification
- [x] Full pytest suite
- [x] Python syntax compilation
- [x] Public JSON Schema and binding verification
- [x] Same-input replay comparison
- [x] Verify requirements met
- [x] Document test results
- **Status:** complete

### Phase 5: Delivery
- [x] Review outputs
- [x] Deliver to user
- **Status:** complete

### Phase 6: Score Improvement — Multi-line Claims
- [x] Parse every expense line in each claim revision
- [x] Evaluate and aggregate each line independently, preserving line findings
- [x] Reconcile Finance activity against the aggregated obligation and payee
- [x] Add regression coverage for multi-line claims and replay/verification
- **Status:** complete

### Phase 7: Score Improvement — Reconciliation and Evidence
- [x] Expand report to reconcile allowed, settled, refunded, net paid, outstanding/overpayment, claim/request statuses, cancellation scope, and exact source IDs
- [x] Preserve queue observations for every batch and expose the four required design decisions in the handoff
- [x] Load the Budget ledger and calculate allocation, commitments, settled, refunded, and available balances
- [x] Retain stale/wrong-subject decisions as visible rejected inputs and enforce permit approval timing
- [x] Record Finance lifecycle statuses without treating accepted/failed/retry-authorized as payment
- [x] Add Drive/Sheets export candidates to native capture while retaining explicit unavailable records on incompatibility
- [x] Run focused tests, schema verification, and a fresh offline replay
- **Status:** complete

### Phase 8: Score Improvement — Interview Adjustments
- [x] Correct budget availability to avoid double-counting settled commitments
- [x] Enforce exact Finance request/currency/obligation linkage and preserve closed request statuses
- [x] Detect duplicate obligations using the client-confirmed identity fields
- [x] Require explicit Finance resolution for recorded exceptions and strict permit timing
- [x] Add focused regression tests and verify a fresh sealed replay
- **Status:** complete

### Phase 9: Score Improvement — Evidence Handoff
- [x] Add case-level ordinary-path and exception evidence matrix to the report
- [x] Add native-source access and limitation table
- [x] Add per-batch repair-queue observations and reconciliation assertions
- [x] Replace stale hard-coded run references with the generated run ID
- [x] Document exact final replay, verification, and handoff commands
- [x] Run the focused tests and verify the final sealed replay
- **Status:** complete

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Use a Python CLI with stdlib-first source adapters and JSON/CSV/Markdown outputs | Keeps the skill portable and makes sealed artifacts and replay deterministic. |
| Group repair work by claim/subject with per-item owner, source, missing fact, next action, and explicit priority chosen by the implementation | The lead delegated queue organization; the requirements require traceability and partial-response handling. |
| Treat corporate privacy rules as an unresolved governance issue | The Travel Administration Lead explicitly said access matrices, redaction, and retention are outside their role; do not invent them. |
| Use source-cache only for the deterministic primary replay and label it offline | Direct URL reads returned HTML wrappers for four non-Notion locations; the earlier retained PDF/XLSX bytes are the only complete usable inputs and are explicitly labelled offline. |
| Never retain an incompatible Google viewer response | A fresh capture returned HTML wrappers containing embedded `AIza…` strings; the capture path now deletes those bytes, records the source as unavailable, and retains only the attempted URL/error. |
| Hold overpayments and cancellation-affected obligations | A negative current balance or confirmed cancellation with linked claim/request needs Finance resolution; it cannot be called complete from a status label alone. |
| Evaluate each expense line independently, then aggregate claim state | The retained claim source includes multi-line claims; first-line-only parsing loses supported costs and makes claim totals/reconciliation incorrect. |
| Keep report aggregates source-explicit | Amounts are separated by claim/receipt sources versus Finance settled/refund activity, with the source IDs named beside each total. |
| Treat stale decisions as rejected inputs | Ignoring them hides a material correction dependency; the queue now retains their subject and revision for repair. |
| Use the client-confirmed budget formula | The new interview states commitments already include settled portions; remaining commitments are commitments less net settled expenditure. |
| Preserve request lifecycle rows after claim closure | Reconciliation must show accepted versus settled requests, so requests are retained even when the claim status becomes closed-reimbursed. |

## Errors Encountered
| Error | Resolution |
| Replay comparison initially differed | Compared an older pre-fix sealed run with the current run; reran current code and confirmed all four normalized batches match. |
| Existing parser only retained the first expense line | Reworking claim parsing and snapshot construction around line-level records; verification will include the supplied multi-line claims. |
| Skill quick validator lacks PyYAML | Invoking it through the configured environment fails with `ModuleNotFoundError: yaml`; pytest, compilation, diff checks, and full sealed replay verification pass. |
|-------|------------|
