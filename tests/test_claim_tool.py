import importlib.util
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("claim_tool", ROOT / "skills/travel-expense-claim/claim_tool.py")
claim_tool = importlib.util.module_from_spec(spec)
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
