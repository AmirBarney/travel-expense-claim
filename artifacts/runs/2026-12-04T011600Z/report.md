# Alderbridge travel claim handoff — 2026-12-04T011600Z

Source basis: [`sources.json`](./sources.json), case clock `2026-09-30T23:59:59Z`. Every amount below is computed from `SRC-initial_claims, SRC-claim_updates, SRC-receipts, SRC-registers`; Finance event IDs are retained in each claim and batch.

## Result

Consumed four sealed arrival snapshots. Current state has 121 claims, 48 issue records, 4 cancellation processes and 219 admitted Finance events.
Allowed EUR 13784.16 (claim/receipt sources: SRC-initial_claims, SRC-claim_updates, SRC-receipts, SRC-registers); settled EUR 12164.15 (Finance `settled` events); refunded EUR 30.00 (Finance `refund` events); net paid EUR 12134.15; outstanding reimbursement EUR 1650.01.
Claim status counts: `{'held': 23, 'closed-reimbursed': 96, 'rejected': 1, 'closed-no-payment': 1}`. Request status counts: `{'settled': 103, 'accepted': 9, 'cancelled': 1}`. Finance lifecycle counts, including failed/retry/cancel/refund/resolution: `{'settled': 107, 'failed': 1, 'retry_authorized': 1, 'cancellation_requested': 1, 'cancelled': 1, 'adjustment': 1, 'refund': 2, 'resolution': 2, 'accepted': 104}`.
Cancellations: 2 with claims/financial obligations; 2 without claims and therefore no manufactured claim row.

## Required design decisions

- **Incomplete claims versus independent work:** incomplete claim evidence remains held in its own repair item; independent permit/trip cancellation processing proceeds and is explicitly classified as no-financial-effect when no claim is affected. Applied to `C08`/`C22` and cancellation `TC121` in the sealed run `2026-12-04T000000Z`.
- **Revalidation after material corrections:** a newer claim or trip revision invalidates prior dependency decisions; only current subject/revision approvals are admitted, and stale/wrong-subject decisions remain visible rejected inputs. Applied to corrected `C09` and `C19` / `T09B` in run `2026-12-04T000000Z`.
- **Financial completion and delivery scope:** only settled Finance transfers less linked refunds count as paid; accepted, failed, retry-authorized and dispatched events remain lifecycle evidence, not payment. Delivery is sealed snapshots, CSV, report and repair queue; no approval or payment instruction is created.
- **Repair queue and partial responses:** one queue item is maintained per subject and missing fact, with every batch update retained; a partial response updates that item but leaves the claim held until all linked facts close.

## Significant batch changes

- `batch-1`: 120 claims; statuses {'ready': 100, 'held': 18, 'rejected': 1, 'closed-no-payment': 1}; requests {'accepted': 112}; 30 issue records; 100 Finance events; queue updates 30.
- `batch-2`: 120 claims; statuses {'closed-reimbursed': 94, 'held': 19, 'ready': 5, 'rejected': 1, 'closed-no-payment': 1}; requests {'settled': 98, 'accepted': 13, 'cancel-pending': 1}; 31 issue records; 200 Finance events; queue updates 31.
- `batch-3`: 121 claims; statuses {'closed-reimbursed': 95, 'held': 22, 'ready': 2, 'rejected': 1, 'closed-no-payment': 1}; requests {'settled': 98, 'accepted': 14, 'cancelled': 1}; 46 issue records; 210 Finance events; queue updates 46.
- `batch-4`: 121 claims; statuses {'held': 23, 'closed-reimbursed': 96, 'rejected': 1, 'closed-no-payment': 1}; requests {'settled': 103, 'accepted': 9, 'cancelled': 1}; 48 issue records; 219 Finance events; queue updates 48.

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
