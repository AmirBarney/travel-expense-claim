# Alderbridge travel claim handoff — 2026-12-04T003000Z

Source basis: [`sources.json`](./sources.json), case clock `2026-09-30T23:59:59Z`, source version `offline-replay`. Every amount below is computed from `SRC-initial_claims, SRC-claim_updates, SRC-receipts, SRC-registers`; Finance event IDs are retained in each claim and batch.

## Result

Consumed four sealed arrival snapshots. Current state has 121 claims, 48 issue records, 4 cancellation processes and 219 admitted Finance events.
Allowed EUR 13784.16 (claim/receipt sources: SRC-initial_claims, SRC-claim_updates, SRC-receipts, SRC-registers); settled EUR 12164.15 (Finance `settled` events); refunded EUR 30.00 (Finance `refund` events); net paid EUR 12134.15; outstanding reimbursement EUR 1650.01.
Claim status counts: `{'held': 23, 'closed-reimbursed': 96, 'rejected': 1, 'closed-no-payment': 1}`. Request status counts: `{'settled': 103, 'accepted': 9, 'cancelled': 1}`. Finance lifecycle counts, including failed/retry/cancel/refund/resolution: `{'settled': 107, 'failed': 1, 'retry_authorized': 1, 'cancellation_requested': 1, 'cancelled': 1, 'adjustment': 1, 'refund': 2, 'resolution': 2, 'accepted': 104}`.
Cancellations: 2 with claims/financial obligations; 2 without claims and therefore no manufactured claim row.

## Source access and scope

The table distinguishes fresh native capture from labelled offline replay. An unavailable source is not treated as complete evidence; its affected scope remains an owned limitation.
| Source | Status | Retained path/hash | Native URL | Affected scope or limitation |
|---|---|---|---|---|
| `SRC-policy` | `read` | `retained/policy.html` / `b3058ad2214bbf048d97a3b54ca385cf88789b3f48564b5bce6d3d47a58ad344` | https://private-pecorino-70e.notion.site/Project-D-Alderbridge-travel-reimbursement-policy-POL-2026-1-3d80b700541e81ed93ebd386abc1dcb0 | labelled offline replay |
| `SRC-initial_claims` | `read` | `retained/initial.pdf` / `b42a28754b1877363e1a25ed4fa1f3865915f44ec9995f7ed15fc9b6eefb08b7` | https://drive.google.com/file/d/13sRj6s_kMeP1hsYGstWWmfkb6SCN1YOS/view | labelled offline replay |
| `SRC-claim_updates` | `read` | `retained/updates.pdf` / `03c15787d18e2928457cd0164b573dc03a3baade0ed26a391ba79c73a568da3b` | https://drive.google.com/file/d/16829RwrGrMCK9oq5TnWuytFewGk_8xQP/view | labelled offline replay |
| `SRC-receipts` | `read` | `retained/receipts.pdf` / `4c3dc47f187ccc5cdd0112e18afaadd3b6363bbb4d96793205ef8f3d4c06fcc8` | https://drive.google.com/file/d/1Ynn1VLH-faRIy91xy95rOWwCBhy5mjjM/view | labelled offline replay |
| `SRC-registers` | `read` | `retained/registers.xlsx` / `0aac34875c47027484fc988494cac80fa35ac15af2add39e9fefefd0cbf002b3` | https://docs.google.com/spreadsheets/d/1338nvKD6rgAdLgGRhYCMMlQyDNLK0sE8pvFWrZAaaxg/edit | labelled offline replay |

## Required design decisions

- **Incomplete claims versus independent work:** incomplete claim evidence remains held in its own repair item; independent permit/trip cancellation processing proceeds and is explicitly classified as no-financial-effect when no claim is affected. Applied to `C08`/`C22` and cancellation `TC121` in sealed run `2026-12-04T003000Z`.
- **Revalidation after material corrections:** a newer claim or trip revision invalidates prior dependency decisions; only current subject/revision approvals are admitted, and stale/wrong-subject decisions remain visible rejected inputs. Applied to corrected `C09`, `C12`, `C18`, `C19`, and `C121` in run `2026-12-04T003000Z`.
- **Financial completion and delivery scope:** only settled Finance transfers less linked refunds count as paid; accepted, failed, retry-authorized and dispatched events remain lifecycle evidence, not payment. Delivery is sealed snapshots, CSV, report and repair queue; no approval or payment instruction is created.
- **Repair queue and partial responses:** one queue item is maintained per subject and missing fact, with every batch observation retained; a partial response updates that item but leaves the claim held until all linked facts close.

## Case and branch evidence

The following matrix is the compact case-level evidence index for the ordinary path and material exceptions; each row links to the sealed batch that produced the result.
| Subject | Branch demonstrated | Latest batch | Result | Evidence |
|---|---|---:|---|---|
| `C01` | overpayment hold and Finance reconciliation | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C02` | director threshold and missing-authority hold | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C08` | missing evidence while independent work continues | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C09` | trip correction and current-revision revalidation | [`batch-4.json`](./batches/batch-4.json) | `closed-reimbursed` | `SRC-claim_updates, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C12` | late-filing exception correction | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-claim_updates, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C14` | human rejection | [`batch-4.json`](./batches/batch-4.json) | `rejected` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C18` | correction during cancellation/Finance wait | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-claim_updates, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C19` | correction with cancellation and refund resolution | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-claim_updates, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C21` | human return | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C22` | missing FX evidence | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C23` | missing destination/category cap | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C114` | partial multi-line evidence | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C116` | multi-line claim with missing FX | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C120` | ordinary multi-line reimbursed path | [`batch-4.json`](./batches/batch-4.json) | `closed-reimbursed` | `SRC-initial_claims, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `C121` | permit cancellation and supported residual cost | [`batch-4.json`](./batches/batch-4.json) | `held` | `SRC-claim_updates, SRC-receipts, SRC-registers`; run `2026-12-04T003000Z` |
| `TC018` | confirmed trip cancellation without financial effect | [`batch-4.json`](./batches/batch-4.json) | `confirmed/no-financial-effect` | `TC018-confirmed, TC018-requested`; run `2026-12-04T003000Z` |
| `TC019` | confirmed trip cancellation with Finance resolution | [`batch-4.json`](./batches/batch-4.json) | `confirmed/resolved` | `TC019-confirmed, TC019-requested`; run `2026-12-04T003000Z` |
| `TC121` | permit cancellation with unresolved Finance disposition | [`batch-4.json`](./batches/batch-4.json) | `confirmed/unresolved` | `TC121-confirmed, TC121-requested`; run `2026-12-04T003000Z` |
| `TC122` | independent trip cancellation without a claim | [`batch-4.json`](./batches/batch-4.json) | `confirmed/no-financial-effect` | `TC122-confirmed, TC122-requested`; run `2026-12-04T003000Z` |

## Significant batch changes

- [`batch-1.json`](./batches/batch-1.json): 120 claims; statuses `{'ready': 100, 'held': 18, 'rejected': 1, 'closed-no-payment': 1}`; requests `{'accepted': 112}`; 30 issue records; 100 Finance events.
- [`batch-2.json`](./batches/batch-2.json): 120 claims; statuses `{'closed-reimbursed': 94, 'held': 19, 'ready': 5, 'rejected': 1, 'closed-no-payment': 1}`; requests `{'settled': 98, 'accepted': 13, 'cancel-pending': 1}`; 31 issue records; 200 Finance events.
- [`batch-3.json`](./batches/batch-3.json): 121 claims; statuses `{'closed-reimbursed': 95, 'held': 22, 'ready': 2, 'rejected': 1, 'closed-no-payment': 1}`; requests `{'settled': 98, 'accepted': 14, 'cancelled': 1}`; 46 issue records; 210 Finance events.
- [`batch-4.json`](./batches/batch-4.json): 121 claims; statuses `{'held': 23, 'closed-reimbursed': 96, 'rejected': 1, 'closed-no-payment': 1}`; requests `{'settled': 103, 'accepted': 9, 'cancelled': 1}`; 48 issue records; 219 Finance events.

## Repair queue views

| Batch | Issue records | Queue observations |
|---|---:|---:|
| [`batch-1.json`](./batches/batch-1.json) | 30 | 30 |
| [`batch-2.json`](./batches/batch-2.json) | 31 | 31 |
| [`batch-3.json`](./batches/batch-3.json) | 46 | 46 |
| [`batch-4.json`](./batches/batch-4.json) | 48 | 48 |

| Queue item | Batch observations | Current owner/status |
|---|---|---|
| `Q-ISSUE-decision-D-C09-1-claim-administration-1` / `C09` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C09-1-claim-budget_owner-1` / `C09` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C18-1-claim-administration-1` / `C18` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C18-1-claim-budget_owner-1` / `C18` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C18-1-claim-supervisor-1` / `C18` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C19-1-claim-administration-1` / `C19` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C19-1-claim-budget_owner-1` / `C19` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C19-1-claim-supervisor-1` / `C19` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C19-2-claim-administration-3` / `C19` | batch-4:opened | claim administrator / open |
| `Q-ISSUE-decision-D-C19-2-claim-budget_owner-3` / `C19` | batch-4:opened | claim administrator / open |
| `Q-ISSUE-decision-D-C19-2-claim-supervisor-3` / `C19` | batch-4:opened | claim administrator / open |
| `Q-ISSUE-decision-D-C121-1-claim-administration-1` / `C121` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C121-1-claim-budget_owner-1` / `C121` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-decision-D-C121-1-claim-supervisor-1` / `C121` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C01-overpayment` / `C01` | batch-4:opened | Finance / open |
| `Q-ISSUE-C02-review` / `C02` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C03-duplicate` / `C03` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C03-review` / `C03` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C08-evidence` / `C08` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C08-review` / `C08` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C10-permit-timing` / `C10` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C10-review` / `C10` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C112-deadline` / `C112` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C112-review` / `C112` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C113-review` / `C113` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C114-evidence-COST-114-2` / `C114` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C114-review` / `C114` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C116-fx-COST-116-2` / `C116` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | Finance / open |
| `Q-ISSUE-C116-review` / `C116` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C117-review` / `C117` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C118-review` / `C118` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C119-review` / `C119` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C12-exception` / `C12` | batch-3:opened, batch-4:still-open | Finance / open |
| `Q-ISSUE-C121-exception` / `C121` | batch-3:opened, batch-4:still-open | Finance / open |
| `Q-ISSUE-C13-review` / `C13` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C14-review` / `C14` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C18-review` / `C18` | batch-3:opened, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C19-finance-match` / `C19` | batch-3:opened, batch-4:still-open | Finance / open |
| `Q-ISSUE-C21-review` / `C21` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C22-fx` / `C22` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | Finance / open |
| `Q-ISSUE-C22-review` / `C22` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C23-cap` / `C23` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C23-review` / `C23` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C24-finance-match` / `C24` | batch-3:opened, batch-4:still-open | Finance / open |
| `Q-ISSUE-C25-permit-timing` / `C25` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C25-review` / `C25` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-C26-review` / `C26` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | claim administrator / open |
| `Q-ISSUE-TC121-finance` / `TC121` | batch-1:opened, batch-2:still-open, batch-3:still-open, batch-4:still-open | Finance / open |

## Reconciliation checks

- **PASS** — claims.csv claim IDs equal final snapshot
- **PASS** — claims.csv allowed totals equal final snapshot
- **PASS** — all cancellation issue references resolve
- **PASS** — Finance admitted events exclude cancellation events
- **PASS** — all retained source hashes match sources.json
- **PASS** — queue subjects have batch observations
- **PASS** — four batch snapshots are present

## Budget ledger

Allocation EUR 20000.00; total commitments EUR 5000.00; net settled EUR 2000.00; remaining commitments EUR 3000.00; available EUR 15000.00. Formula: allocation minus net settled expenditure minus remaining commitments. Commitments include their settled portions. Source: `SRC-registers` (Budget sheet).

## Operational handling

Repair work is one queue item per subject and missing fact. Partial evidence updates the item; the claim remains held until every linked issue is resolved. See [`repair_queue.json`](./repair_queue.json).

## Outstanding work

- `ISSUE-decision-D-C09-1-claim-administration-1` — owner: **claim administrator**; Decision D-C09-1-claim-administration-1 is a stale or wrong-subject input (subject C09, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C09-1-claim-budget_owner-1` — owner: **claim administrator**; Decision D-C09-1-claim-budget_owner-1 is a stale or wrong-subject input (subject C09, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C18-1-claim-administration-1` — owner: **claim administrator**; Decision D-C18-1-claim-administration-1 is a stale or wrong-subject input (subject C18, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C18-1-claim-budget_owner-1` — owner: **claim administrator**; Decision D-C18-1-claim-budget_owner-1 is a stale or wrong-subject input (subject C18, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C18-1-claim-supervisor-1` — owner: **claim administrator**; Decision D-C18-1-claim-supervisor-1 is a stale or wrong-subject input (subject C18, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C19-1-claim-administration-1` — owner: **claim administrator**; Decision D-C19-1-claim-administration-1 is a stale or wrong-subject input (subject C19, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C19-1-claim-budget_owner-1` — owner: **claim administrator**; Decision D-C19-1-claim-budget_owner-1 is a stale or wrong-subject input (subject C19, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C19-1-claim-supervisor-1` — owner: **claim administrator**; Decision D-C19-1-claim-supervisor-1 is a stale or wrong-subject input (subject C19, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C19-2-claim-administration-3` — owner: **claim administrator**; Decision D-C19-2-claim-administration-3 is a stale or wrong-subject input (subject C19, revision 2). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C19-2-claim-budget_owner-3` — owner: **claim administrator**; Decision D-C19-2-claim-budget_owner-3 is a stale or wrong-subject input (subject C19, revision 2). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C19-2-claim-supervisor-3` — owner: **claim administrator**; Decision D-C19-2-claim-supervisor-3 is a stale or wrong-subject input (subject C19, revision 2). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C121-1-claim-administration-1` — owner: **claim administrator**; Decision D-C121-1-claim-administration-1 is a stale or wrong-subject input (subject C121, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C121-1-claim-budget_owner-1` — owner: **claim administrator**; Decision D-C121-1-claim-budget_owner-1 is a stale or wrong-subject input (subject C121, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-decision-D-C121-1-claim-supervisor-1` — owner: **claim administrator**; Decision D-C121-1-claim-supervisor-1 is a stale or wrong-subject input (subject C121, revision 1). Next: Retain as rejected input and obtain a decision for the current subject revision. Sources: SRC-registers.
- `ISSUE-C01-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C02-review` — owner: **claim administrator**; missing approval roles: director. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C03-duplicate` — owner: **claim administrator**; Claim contains a duplicate employee/trip/cost/currency/gross-amount obligation. Next: Confirm which accepted obligation is authoritative before reimbursement. Sources: SRC-claim_updates, SRC-initial_claims, SRC-registers.
- `ISSUE-C03-review` — owner: **claim administrator**; Duplicate obligation requires resolution. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C08-evidence` — owner: **claim administrator**; Receipt or merchant payment evidence is missing. Next: Supply matching receipt and settled merchant payment evidence. Sources: SRC-initial_claims, SRC-receipts, SRC-registers.
- `ISSUE-C08-review` — owner: **claim administrator**; Awaiting complete evidence and authorized review decisions. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C10-permit-timing` — owner: **claim administrator**; Permit P10 approval is not recorded by first commitment 2026-09-01. Next: Obtain a permit approval recorded before the first commitment. Sources: SRC-registers.
- `ISSUE-C10-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C112-deadline` — owner: **claim administrator**; Claim was submitted after the filing deadline 2026-09-01. Next: Obtain a recorded late-filing exception or correct the submission record. Sources: SRC-initial_claims, SRC-registers.
- `ISSUE-C112-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C113-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C114-evidence-COST-114-2` — owner: **claim administrator**; Receipt or merchant payment evidence is missing. Next: Supply matching receipt and settled merchant payment evidence. Sources: SRC-initial_claims, SRC-receipts, SRC-registers.
- `ISSUE-C114-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C116-fx-COST-116-2` — owner: **Finance**; No applicable EUR conversion rate. Next: Supply Finance rate for the payment date and currency. Sources: SRC-initial_claims, SRC-receipts, SRC-registers.
- `ISSUE-C116-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C117-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C118-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C119-review` — owner: **claim administrator**; missing approval roles: director. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C12-exception` — owner: **Finance**; Finance has not issued an explicit scoped resolution for the recorded exception. Next: Record an explicit Finance resolution for this claim and cost version. Sources: SRC-claim_updates, SRC-registers.
- `ISSUE-C121-exception` — owner: **Finance**; Finance has not issued an explicit scoped resolution for the recorded exception. Next: Record an explicit Finance resolution for this claim and cost version. Sources: SRC-claim_updates, SRC-registers.
- `ISSUE-C13-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C14-review` — owner: **claim administrator**; D-C14-1-claim-budget_owner-1: human outcome is reject (Client work was cancelled.); missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C18-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C19-finance-match` — owner: **Finance**; F-C19-accepted: obligation amount does not equal reviewed entitlement in cents. Next: Correct the Finance request, payee, currency, or obligation linkage. Sources: SRC-registers.
- `ISSUE-C21-review` — owner: **claim administrator**; D-C21-1-claim-budget_owner-1: human outcome is return (Budget owner requests a funding review before committing.); missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C22-fx` — owner: **Finance**; No applicable EUR conversion rate. Next: Supply Finance rate for the payment date and currency. Sources: SRC-initial_claims, SRC-receipts, SRC-registers.
- `ISSUE-C22-review` — owner: **claim administrator**; Awaiting complete evidence and authorized review decisions. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C23-cap` — owner: **claim administrator**; No cap supplied for BE/lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C23-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C24-finance-match` — owner: **Finance**; F-C24-accepted: obligation amount does not equal reviewed entitlement in cents. Next: Correct the Finance request, payee, currency, or obligation linkage. Sources: SRC-registers.
- `ISSUE-C25-permit-timing` — owner: **claim administrator**; Permit P25 has no recorded approval before the first commitment. Next: Obtain a permit approval recorded before the first commitment. Sources: SRC-registers.
- `ISSUE-C25-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C26-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-TC121-finance` — owner: **Finance**; Confirmed cancellation affects a claim or request without a Finance disposition. Next: Confirm cancellation, refund, or other financial resolution for the linked obligation. Sources: SRC-registers.

## Sealed outputs

- [`claims.csv`](./claims.csv)
- [`batch-1.json`](./batches/batch-1.json) through [`batch-4.json`](./batches/batch-4.json)
- [`repair_queue.json`](./repair_queue.json)

This report does not create approvals or payment instructions. Finance activity is observed only when supplied in the Finance register. Privacy access, redaction and retention policy remains an owned governance issue where the native sources do not define it.
