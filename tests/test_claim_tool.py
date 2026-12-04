import importlib.util
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("claim_tool", ROOT / "skills/travel-expense-claim/claim_tool.py")
claim_tool = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = claim_tool
spec.loader.exec_module(claim_tool)

def test_decimal_half_up_conversion():
    assert claim_tool.eur_cents("100.005", Decimal("1")) == 10001
    assert claim_tool.eur_cents("600", Decimal("0.9")) == 54000

def test_snapshot_validator_accepts_minimal_shape():
    snapshot = {
        "schema_version": "travel-claim-snapshot/2", "run_id": "r", "batch_id": "batch-1",
        "predecessor": None, "source_binding": {"path": "sources.json", "sha256": "0" * 64},
        "claims": [], "requests": [], "travel_cancellations": [], "admitted_event_ids": [], "issues": []
    }
    assert claim_tool.validate_snapshot(snapshot) == []

def test_requested_cancellation_cannot_have_confirmation_time():
    snapshot = {
        "schema_version": "travel-claim-snapshot/2", "run_id": "r", "batch_id": "batch-1",
        "predecessor": None, "source_binding": {"path": "sources.json", "sha256": "0" * 64},
        "claims": [], "requests": [], "admitted_event_ids": [], "issues": [],
        "travel_cancellations": [{"cancellation_id": "c", "status": "requested", "confirmed_at": "bad", "effective_at": None, "admitted_cancellation_event_ids": ["x"], "issue_record_ids": []}]
    }
    assert any("requested cancellation" in x for x in claim_tool.validate_snapshot(snapshot))

def test_filing_deadline_clamps_end_of_month():
    assert claim_tool.filing_deadline("2026-01-31") == claim_tool.date(2026, 3, 31)
    assert claim_tool.filing_deadline("2026-11-30") == claim_tool.date(2027, 1, 30)

def test_cap_for_returns_policy_cap_only_for_capped_categories():
    data = claim_tool.Data([], {}, {}, {}, {}, {}, [{
        "Destination": "NL", "Category": "meals", "Effective from": "2026-01-01", "Effective to": "2026-12-31", "Amount per unit": 40
    }], [], [], [])
    cap, error = claim_tool.cap_for(data, {"Destination": "NL"}, {"Category": "meals", "Issued date": "2026-09-01"})
    assert cap == claim_tool.Decimal("40") and error is None
    assert claim_tool.cap_for(data, {"Destination": "NL"}, {"Category": "transport"}) == (None, None)

def test_finance_summary_rejects_wrong_request_or_currency():
    data = claim_tool.Data([], {}, {}, {}, {}, {}, [], [], [
        {"Activity reference": "F", "Arrival batch": 1, "Activity type": "accepted", "Request reference": "REQ-OTHER",
         "Claim reference": "C", "Payee ID": "E", "Currency": "USD", "Obligation (EUR)": 10}], [], [])
    result = claim_tool.finance_summary(data, "C", "E", 1, 1000)
    assert len(result["match_problems"]) == 2

def test_permit_approval_must_precede_commitment_date():
    data = claim_tool.Data([], {}, {}, {}, {}, {}, [], [
        {"Decision reference": "D", "Arrival batch": 1, "Subject reference": "P", "Outcome": "approve", "Decision time (UTC)": "2026-09-01T12:00:00Z"}], [], [])
    trip = {"International": True, "Permit reference": "P", "First commitment date": "2026-09-01"}
    assert claim_tool.permit_timing_problem(data, {}, trip, 1) is not None

def test_multiline_claim_preserves_and_aggregates_each_expense_line():
    data = claim_tool.Data(
        [],
        {"COST-A": {"Employee": "E", "Currency": "EUR", "Gross amount": 100, "Category": "transport"},
         "COST-B": {"Employee": "E", "Currency": "EUR", "Gross amount": 200, "Category": "transport"}},
        {"COST-A": {"Employee ID": "E", "Payment status": "settled"},
         "COST-B": {"Employee ID": "E", "Payment status": "settled"}},
        {"T": {"End date": "2026-01-01", "International": False}},
        {"E": {"Administration reviewer": "A", "Budget owner": "B", "Supervisor": "S"}},
        {"EUR": Decimal("1")}, [],
        [{"Decision reference": role, "Arrival batch": 1, "Subject reference": "C", "Revision": 1,
          "Review roles": role, "Reviewer": reviewer, "Outcome": "approve"}
         for role, reviewer in (("administration", "A"), ("budget_owner", "B"), ("supervisor", "S"))],
        [], [])
    claim = {"claim_id": "C", "revision": 1, "employee": "E", "trip": "T", "trip_revision": 1,
             "submitted": "2026-02-01", "costs": [
                 {"cost_id": "COST-A", "amount": "100", "currency": "EUR"},
                 {"cost_id": "COST-B", "amount": "200", "currency": "EUR"}], "exception": None}
    issues = []
    result, request = claim_tool.build_multiline_claim(data, claim, data.trips["T"], 1,
        lambda *args: issues.append(args), [])
    assert len(result["lines"]) == 2
    assert result["allowed_cents"] == 30000
    assert result["status"] == "ready"
    assert request["amount_cents"] == 30000
