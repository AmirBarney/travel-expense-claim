# Alderbridge travel claim handoff — 2026-12-03T233500Z

Source basis: [`sources.json`](./sources.json), case clock `2026-09-30T23:59:59Z`.

## Result

Consumed four sealed arrival snapshots. Current state has 121 claims, 95 issue records, 4 cancellation processes and 106 admitted Finance events.

## Operational handling

Repair work is one queue item per subject and missing fact. Partial evidence updates the item; the claim remains held until every linked issue is resolved. See [`repair_queue.json`](./repair_queue.json).

## Outstanding work

- `ISSUE-C01-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C08-evidence` — owner: **claim administrator**; Receipt or merchant payment evidence is missing. Next: Supply matching receipt and settled merchant payment evidence.
- `ISSUE-C08-review` — owner: **claim administrator**; Awaiting complete evidence and authorized review decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C10-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C108-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C109-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C112-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C113-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C114-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C115-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C116-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C120-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C13-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C18-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C19-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C20-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C22-fx` — owner: **Finance**; No applicable EUR conversion rate. Next: Supply Finance rate for the payment date and currency.
- `ISSUE-C22-review` — owner: **claim administrator**; Awaiting complete evidence and authorized review decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C23-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C25-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C26-review` — owner: **claim administrator**; Awaiting supplied authorization decisions. Next: Obtain or correct the missing decision/evidence before dispatch.
- `ISSUE-C27-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C28-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C29-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C30-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C31-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C32-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C33-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C34-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.
- `ISSUE-C35-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure.

## Sealed outputs

- [`claims.csv`](./claims.csv)
- [`batch-1.json`](./batches/batch-1.json) through [`batch-4.json`](./batches/batch-4.json)
- [`repair_queue.json`](./repair_queue.json)

This report does not create approvals or payment instructions. Finance activity is observed only when supplied in the Finance register. Privacy access, redaction and retention policy remains an owned governance issue where the native sources do not define it.
