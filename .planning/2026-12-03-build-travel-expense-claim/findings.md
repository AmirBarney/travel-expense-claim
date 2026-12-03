# Findings & Decisions

## Requirements
- Build a reusable Agent Skill under `skills/travel-expense-claim/` and replace the starter README with exact setup, batch, replay, verification, and handoff instructions.
- Every fresh run must attempt the five native URLs: Notion policy, three Drive PDF binders, and Travel registers Sheets workbook; retain complete relevant content used and bind it in `sources.json`.
- Business clock: 2026-11-15, Europe/Amsterdam; money in EUR cents; half-up rounding; date-only values are local calendar dates.
- International trips always need a permit before financial commitment; domestic trips skip permits. Director approval is strictly above EUR 1,000 for estimated international trip cost or reviewed entitlement.
- Claims require version, submission date, linked trip, receipt and settled merchant transaction matching; ordinary deadline is two calendar months after trip end. New correction costs use their own first filing date; unchanged costs retain theirs.
- Human decisions remain with administration, budget owner, supervisor, director, and Finance. The skill validates/prepares and records authorized scenario decisions; it does not approve, request, book, or pay.
- Payment reconciliation uses Finance activity, matches obligation and payee, and computes transfers less confirmed refunds; discrepancies remain held for Finance.
- No-claim cancellation: employee requests, supervisor confirms, and no-financial-effect closes the process when there are no costs/requests; Finance disposition is required when costs exist.
- Queue: group by claim or responsible person; preserve subject, revision, source, missing fact, owner, next action; partial evidence updates individual items while claim remains held until complete.
- Corporate privacy access/redaction/retention rules are unavailable from the interview and must be recorded as an unresolved governance issue, not guessed.

## Research Findings
- Starter repo contains `snapshot.schema.json`, `README.md`, interview exports, and Entire configuration; no runtime implementation exists.
- Snapshot schema requires `travel-claim-snapshot/2`, predecessor/source bindings, claims, requests, cancellations, Finance event IDs, and resolvable issues.

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| Keep source content under each run's retained-content directory and hash bytes from disk | Makes source bindings auditable and prevents URL/hash-only evidence. |
| Make a new run directory immutable once sealed; replay reads retained sources and prior snapshots without overwriting | Required by the task for retry/replay identity preservation. |

## Issues Encountered
| Issue | Resolution |
|-------|------------|

## Resources
-
