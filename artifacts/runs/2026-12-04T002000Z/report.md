# Alderbridge travel claim handoff — 2026-12-04T002000Z

Source basis: [`sources.json`](./sources.json), case clock `2026-09-30T23:59:59Z`.

## Result

Consumed four sealed arrival snapshots. Current state has 121 claims, 26 issue records, 4 cancellation processes and 219 admitted Finance events.
Known current amounts: allowed EUR 13784.16; net settled/refunded EUR 12134.15; outstanding EUR 1650.01 where the obligation is known.

## Significant batch changes

- `batch-1`: 120 claims, 28 open issue records, 100 admitted Finance events
- `batch-2`: 120 claims, 29 open issue records, 200 admitted Finance events
- `batch-3`: 121 claims, 27 open issue records, 210 admitted Finance events
- `batch-4`: 121 claims, 26 open issue records, 219 admitted Finance events

## Operational handling

Repair work is one queue item per subject and missing fact. Partial evidence updates the item; the claim remains held until every linked issue is resolved. See [`repair_queue.json`](./repair_queue.json).

## Outstanding work

- `ISSUE-C01-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C02-review` — owner: **claim administrator**; missing approval roles: director. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C08-evidence` — owner: **claim administrator**; Receipt or merchant payment evidence is missing. Next: Supply matching receipt and settled merchant payment evidence. Sources: SRC-initial_claims, SRC-receipts, SRC-registers.
- `ISSUE-C08-review` — owner: **claim administrator**; Awaiting complete evidence and authorized review decisions. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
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
- `ISSUE-C13-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C14-review` — owner: **claim administrator**; D-C14-1-claim-budget_owner-1: human outcome is reject (Client work was cancelled.); missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C18-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C21-review` — owner: **claim administrator**; D-C21-1-claim-budget_owner-1: human outcome is return (Budget owner requests a funding review before committing.); missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C22-fx` — owner: **Finance**; No applicable EUR conversion rate. Next: Supply Finance rate for the payment date and currency. Sources: SRC-initial_claims, SRC-receipts, SRC-registers.
- `ISSUE-C22-review` — owner: **claim administrator**; Awaiting complete evidence and authorized review decisions. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C23-cap` — owner: **claim administrator**; No cap supplied for BE/lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C23-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C25-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C26-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-TC121-finance` — owner: **Finance**; Confirmed cancellation affects a claim or request without a Finance disposition. Next: Confirm cancellation, refund, or other financial resolution for the linked obligation. Sources: SRC-registers.

## Sealed outputs

- [`claims.csv`](./claims.csv)
- [`batch-1.json`](./batches/batch-1.json) through [`batch-4.json`](./batches/batch-4.json)
- [`repair_queue.json`](./repair_queue.json)

This report does not create approvals or payment instructions. Finance activity is observed only when supplied in the Finance register. Privacy access, redaction and retention policy remains an owned governance issue where the native sources do not define it.
