# Alderbridge travel claim handoff — 2026-12-03T235600Z

Source basis: [`sources.json`](./sources.json), case clock `2026-09-30T23:59:59Z`.

## Result

Consumed four sealed arrival snapshots. Current state has 121 claims, 165 issue records, 4 cancellation processes and 219 admitted Finance events.
Known current amounts: allowed EUR 10042.10; net settled/refunded EUR 12134.15; outstanding EUR -2092.05 where the obligation is known.

## Significant batch changes

- `batch-1`: 120 claims, 114 open issue records, 100 admitted Finance events
- `batch-2`: 120 claims, 166 open issue records, 200 admitted Finance events
- `batch-3`: 121 claims, 165 open issue records, 210 admitted Finance events
- `batch-4`: 121 claims, 165 open issue records, 219 admitted Finance events

## Operational handling

Repair work is one queue item per subject and missing fact. Partial evidence updates the item; the claim remains held until every linked issue is resolved. See [`repair_queue.json`](./repair_queue.json).

## Outstanding work

- `ISSUE-C01-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C02-review` — owner: **claim administrator**; missing approval roles: director. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C04-review` — owner: **claim administrator**; D-C04-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C06-review` — owner: **claim administrator**; D-C06-1-claim-director-1: reviewer DIR-01 is not the registered director authority. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C07-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C07-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C08-evidence` — owner: **claim administrator**; Receipt or merchant payment evidence is missing. Next: Supply matching receipt and settled merchant payment evidence. Sources: SRC-initial_claims, SRC-receipts, SRC-registers.
- `ISSUE-C08-review` — owner: **claim administrator**; Awaiting complete evidence and authorized review decisions. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C10-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C101-review` — owner: **claim administrator**; D-C101-1-claim-director-1: reviewer DIR-01 is not the registered director authority. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C102-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C102-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C103-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C103-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C104-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C104-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C105-cap` — owner: **claim administrator**; CAP-meals. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C105-review` — owner: **claim administrator**; CAP-meals. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C106-cap` — owner: **claim administrator**; CAP-meals. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C106-review` — owner: **claim administrator**; CAP-meals. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C107-cap` — owner: **claim administrator**; CAP-meals. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C107-review` — owner: **claim administrator**; CAP-meals. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C108-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C109-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C112-deadline` — owner: **claim administrator**; Claim was submitted after the filing deadline 2026-09-01. Next: Obtain a recorded late-filing exception or correct the submission record. Sources: SRC-initial_claims, SRC-registers.
- `ISSUE-C112-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C113-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C114-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C115-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C116-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C116-review` — owner: **claim administrator**; missing approval roles: administration, budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C120-review` — owner: **claim administrator**; D-C120-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C120-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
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
- `ISSUE-C27-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C28-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C29-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C29-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C30-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C31-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C31-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C32-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C33-review` — owner: **claim administrator**; D-C33-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C33-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C34-review` — owner: **claim administrator**; D-C34-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C34-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C35-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C35-review` — owner: **claim administrator**; D-C35-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C36-review` — owner: **claim administrator**; D-C36-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C36-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C37-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C37-review` — owner: **claim administrator**; D-C37-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C38-review` — owner: **claim administrator**; D-C38-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C38-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C39-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C40-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C41-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C41-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C42-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C43-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C43-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C44-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C45-review` — owner: **claim administrator**; D-C45-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C45-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C46-review` — owner: **claim administrator**; D-C46-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C46-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C47-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C47-review` — owner: **claim administrator**; D-C47-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C48-review` — owner: **claim administrator**; D-C48-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C48-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C49-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C49-review` — owner: **claim administrator**; D-C49-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C50-review` — owner: **claim administrator**; D-C50-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C50-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C51-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C52-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C53-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C53-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C54-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C55-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C55-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C56-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C57-review` — owner: **claim administrator**; D-C57-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C57-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C58-review` — owner: **claim administrator**; D-C58-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C58-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C59-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C59-review` — owner: **claim administrator**; D-C59-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C60-review` — owner: **claim administrator**; D-C60-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C60-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C61-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C61-review` — owner: **claim administrator**; D-C61-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C62-review` — owner: **claim administrator**; D-C62-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C62-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C63-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C64-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C65-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C65-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C66-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C67-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C67-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C68-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C69-review` — owner: **claim administrator**; D-C69-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C69-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C70-review` — owner: **claim administrator**; D-C70-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C70-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C71-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C71-review` — owner: **claim administrator**; D-C71-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C72-review` — owner: **claim administrator**; D-C72-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C72-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C73-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C73-review` — owner: **claim administrator**; D-C73-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C74-review` — owner: **claim administrator**; D-C74-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C74-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C75-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C76-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C77-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C77-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C78-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C79-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C79-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C80-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C81-review` — owner: **claim administrator**; D-C81-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C81-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C82-review` — owner: **claim administrator**; D-C82-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C82-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C83-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C83-review` — owner: **claim administrator**; D-C83-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C84-review` — owner: **claim administrator**; D-C84-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C84-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C85-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C85-review` — owner: **claim administrator**; D-C85-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C86-review` — owner: **claim administrator**; D-C86-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C86-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C87-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C88-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C89-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C89-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C90-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C91-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C91-review` — owner: **claim administrator**; CAP-lodging. Next: Obtain or correct the missing decision/evidence before dispatch. Sources: SRC-registers.
- `ISSUE-C92-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C93-review` — owner: **claim administrator**; D-C93-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C93-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C94-review` — owner: **claim administrator**; D-C94-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C94-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C95-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C95-review` — owner: **claim administrator**; D-C95-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C96-review` — owner: **claim administrator**; D-C96-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C96-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-C97-cap` — owner: **claim administrator**; CAP-lodging. Next: Confirm the applicable cap or provide a policy decision. Sources: SRC-receipts, SRC-registers.
- `ISSUE-C97-review` — owner: **claim administrator**; D-C97-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C98-review` — owner: **claim administrator**; D-C98-1-claim-budget_owner-supervisor-1: reviewer LEAD-01 is not the registered budget_owner
supervisor authority; missing approval roles: budget_owner, supervisor. Next: Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch. Sources: SRC-registers.
- `ISSUE-C98-overpayment` — owner: **Finance**; Admitted Finance payment exceeds the current authorized obligation. Next: Reconcile the overpayment or linked refund before closure. Sources: SRC-registers.
- `ISSUE-TC019-finance` — owner: **Finance**; Confirmed cancellation affects a claim or request without a Finance disposition. Next: Confirm cancellation, refund, or other financial resolution for the linked obligation. Sources: .
- `ISSUE-TC121-finance` — owner: **Finance**; Confirmed cancellation affects a claim or request without a Finance disposition. Next: Confirm cancellation, refund, or other financial resolution for the linked obligation. Sources: .

## Sealed outputs

- [`claims.csv`](./claims.csv)
- [`batch-1.json`](./batches/batch-1.json) through [`batch-4.json`](./batches/batch-4.json)
- [`repair_queue.json`](./repair_queue.json)

This report does not create approvals or payment instructions. Finance activity is observed only when supplied in the Finance register. Privacy access, redaction and retention policy remains an owned governance issue where the native sources do not define it.
