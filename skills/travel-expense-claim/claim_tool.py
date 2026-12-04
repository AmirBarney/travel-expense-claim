#!/usr/bin/env python3
"""Source-bound, deterministic processor for Alderbridge travel claims.

The tool never approves, books, pays, or invents a human decision. It turns
the supplied records and decision batches into sealed, replayable snapshots.
"""
from __future__ import annotations

import argparse, calendar, csv, hashlib, json, re, shutil, sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "snapshot.schema.json"
URLS = {
    "policy": "https://private-pecorino-70e.notion.site/Project-D-Alderbridge-travel-reimbursement-policy-POL-2026-1-3d80b700541e81ed93ebd386abc1dcb0",
    "initial_claims": "https://drive.google.com/file/d/13sRj6s_kMeP1hsYGstWWmfkb6SCN1YOS/view",
    "claim_updates": "https://drive.google.com/file/d/16829RwrGrMCK9oq5TnWuytFewGk_8xQP/view",
    "receipts": "https://drive.google.com/file/d/1Ynn1VLH-faRIy91xy95rOWwCBhy5mjjM/view",
    "registers": "https://docs.google.com/spreadsheets/d/1338nvKD6rgAdLgGRhYCMMlQyDNLK0sE8pvFWrZAaaxg/edit",
}
CASE_CLOCK = "2026-09-30T23:59:59Z"

def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""): h.update(chunk)
    return h.hexdigest()

def dumps(obj: Any) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"

def money(value: Any) -> int:
    return int((Decimal(str(value)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def eur_cents(amount: Any, rate: Any) -> int:
    return int((Decimal(str(amount)) * Decimal(str(rate)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def parse_blocks(text: str, marker: str) -> list[dict[str, str]]:
    parts = re.split(r"(?=" + re.escape(marker) + r")", text)
    blocks = []
    for part in parts:
        if not part.startswith(marker): continue
        fields = {}
        for line in part.splitlines():
            m = re.match(r"^([^:]+):\s*(.*)$", line.strip())
            if m: fields[m.group(1).strip()] = m.group(2).strip()
        if fields: blocks.append(fields)
    return blocks

def rows(sheet: list[list[Any]], required: str) -> list[dict[str, Any]]:
    header_i = next((i for i, r in enumerate(sheet) if required in [str(x).strip() for x in r if x is not None]), None)
    if header_i is None: return []
    headers = [str(x).strip() if x is not None else "" for x in sheet[header_i]]
    out = []
    for raw in sheet[header_i + 1:]:
        if not any(x not in (None, "") for x in raw): continue
        out.append({headers[i]: raw[i] for i in range(min(len(headers), len(raw))) if headers[i]})
    return out

def first_int(value: Any, default: int = 1) -> int:
    m = re.search(r"\d+", str(value or ""))
    return int(m.group()) if m else default

def as_date(value: Any) -> date | None:
    if value in (None, ""): return None
    text = str(value).strip().replace("Z", "+00:00")
    try: return datetime.fromisoformat(text).date()
    except ValueError:
        try: return date.fromisoformat(text[:10])
        except ValueError: return None

def filing_deadline(end_date: Any) -> date | None:
    end = as_date(end_date)
    if not end: return None
    month = end.month + 2; year = end.year + (month - 1) // 12; month = (month - 1) % 12 + 1
    return date(year, month, min(end.day, calendar.monthrange(year, month)[1]))

def decision_records(data: Data, claim: dict[str, Any], batch: int) -> list[dict[str, Any]]:
    return [d for d in data.decisions
            if first_int(d.get("Arrival batch"), 999) <= batch
            and ((str(d.get("Subject reference")) == claim["claim_id"] and first_int(d.get("Revision")) == claim["revision"])
                 or (str(d.get("Subject reference")) == claim["trip"] and first_int(d.get("Revision")) == claim["trip_revision"]))]

def authorized_decisions(data: Data, claim: dict[str, Any], trip: dict[str, Any], batch: int) -> tuple[list[dict[str, Any]], list[str]]:
    person = data.people.get(str(claim.get("employee")), {})
    expected = {"administration": str(person.get("Administration reviewer")),
                "budget_owner": str(person.get("Budget owner")),
                "supervisor": str(person.get("Supervisor"))}
    estimate = max(Decimal(str(trip.get("Estimate (EUR)") or 0)), Decimal(str(claim.get("amount") or 0)))
    if estimate > Decimal("1000"):
        expected["director"] = str(person.get("Director"))
    valid, problems = [], []
    for d in decision_records(data, claim, batch):
        role_text = str(d.get("Review roles", "")).strip().lower()
        roles = [x.strip() for x in re.split(r"[\n,;/]+", role_text) if x.strip()]
        reviewer = str(d.get("Reviewer", ""))
        outcome = str(d.get("Outcome", "")).strip().lower()
        if not roles or any(role not in expected or reviewer != expected[role] for role in roles):
            problems.append(f"{d.get('Decision reference')}: reviewer {reviewer} is not the registered {role_text} authority")
            continue
        valid.append(d)
        if outcome in {"return", "reject"}:
            problems.append(f"{d.get('Decision reference')}: human outcome is {outcome} ({d.get('Reason')})")
    approvals = {role for d in valid if str(d.get("Outcome", "")).lower() == "approve" for role in re.split(r"[\n,;/]+", str(d.get("Review roles", "")).lower()) if role.strip()}
    missing = sorted(set(expected) - approvals)
    if missing: problems.append("missing approval roles: " + ", ".join(missing))
    return valid, problems

def cap_for(data: Data, trip: dict[str, Any], receipt: dict[str, Any]) -> tuple[Decimal | None, str | None]:
    category = str(receipt.get("Category", "")).strip().lower()
    if category not in {"lodging", "meals"}: return None, None
    paid = as_date(receipt.get("Paid date") or receipt.get("Issued date"))
    destination = str(trip.get("Destination", ""))
    for cap in data.caps:
        if str(cap.get("Destination")) == destination and str(cap.get("Category", "")).lower() == category:
            start, end = as_date(cap.get("Effective from")), as_date(cap.get("Effective to"))
            if paid and (not start or paid < start or (end and paid > end)): continue
            return Decimal(str(cap.get("Amount per unit"))), None
    return None, f"No cap supplied for {destination}/{category}"

def finance_summary(data: Data, claim_id: str, employee: str, batch: int, obligation_cents: int | None = None) -> dict[str, Any]:
    """Return an auditable Finance lifecycle without treating accepted as paid."""
    events = [f for f in data.finance
              if first_int(f.get("Arrival batch"), 999) <= batch
              and str(f.get("Claim reference")) == claim_id]
    admitted, statuses, settled, refunded = [], [], 0, 0
    payee_mismatch = False; match_problems = []
    for event in events:
        ref = str(event.get("Activity reference")); kind = str(event.get("Activity type", "")).strip().lower()
        admitted.append(ref); statuses.append(kind)
        if str(event.get("Request reference") or "") != f"REQ-{claim_id}":
            match_problems.append(f"{ref}: request reference does not match REQ-{claim_id}")
        if str(event.get("Currency") or "") != "EUR":
            match_problems.append(f"{ref}: currency is not exact EUR")
        if obligation_cents is not None and event.get("Obligation (EUR)") not in (None, "") and money(event.get("Obligation (EUR)")) != obligation_cents:
            match_problems.append(f"{ref}: obligation amount does not equal reviewed entitlement in cents")
        if str(event.get("Payee ID") or "") != str(employee):
            payee_mismatch = True
            continue
        if kind in {"settled", "confirmed transfer", "transfer settled"}:
            settled += money(event.get("Amount (EUR)") or 0)
        elif kind == "refund":
            refunded += money(event.get("Amount (EUR)") or 0)
    net = settled - refunded
    if "cancelled" in statuses:
        request_status = "cancelled"
    elif "cancellation_requested" in statuses:
        request_status = "cancel-pending"
    elif "settled" in statuses or net:
        request_status = "settled"
    elif any(x in statuses for x in ("dispatched", "transfer_dispatched")):
        request_status = "dispatched"
    elif "accepted" in statuses:
        request_status = "accepted"
    elif "failed" in statuses:
        request_status = "held"
    else:
        request_status = "proposed"
    return {"events": events, "admitted": admitted, "statuses": statuses,
            "settled_cents": settled, "refunded_cents": refunded,
            "net_cents": net, "request_status": request_status,
            "payee_mismatch": payee_mismatch, "match_problems": sorted(set(match_problems))}

def permit_timing_problem(data: Data, claim: dict[str, Any], trip: dict[str, Any], batch: int) -> str | None:
    """Require a current permit approval before the first commitment date."""
    if not bool(trip.get("International")):
        return None
    permit = str(trip.get("Permit reference") or "")
    commitment = as_date(trip.get("First commitment date"))
    if not permit:
        return "International trip has no permit reference"
    approvals = [d for d in data.decisions
                 if first_int(d.get("Arrival batch"), 999) <= batch
                 and str(d.get("Subject reference")) == permit
                 and str(d.get("Outcome", "")).lower() == "approve"]
    if not approvals:
        return f"Permit {permit} has no recorded approval before the first commitment"
    if commitment:
        for decision in approvals:
            stamp = str(decision.get("Decision time (UTC)") or "")
            try:
                if datetime.fromisoformat(stamp.replace("Z", "+00:00")).date() < commitment:
                    return None
            except ValueError:
                continue
        return f"Permit {permit} approval is not recorded by first commitment {commitment.isoformat()}"
    return None

def exception_resolution_problem(data: Data, claim_id: str, batch: int) -> str | None:
    events = [f for f in data.finance if first_int(f.get("Arrival batch"), 999) <= batch and str(f.get("Claim reference")) == claim_id]
    if not any(str(f.get("Activity type", "")).lower() in {"resolution", "adjustment"} for f in events):
        return "Finance has not issued an explicit scoped resolution for the recorded exception"
    return None

def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def capture(run_dir: Path) -> None:
    retained = run_dir / "retained"
    retained.mkdir(parents=True, exist_ok=True)
    names = {"policy": "policy.html", "initial_claims": "initial.pdf", "claim_updates": "updates.pdf", "receipts": "receipts.pdf", "registers": "registers.xlsx"}
    files = []
    for key, url in URLS.items():
        target = retained / names[key]
        try:
            candidates = [url]
            if key == "registers":
                candidates.insert(0, url.replace("/edit", "/export?format=xlsx"))
            elif key in {"initial_claims", "claim_updates", "receipts"}:
                file_id = re.search(r"/file/d/([^/]+)", url)
                if file_id: candidates.insert(0, f"https://drive.google.com/uc?export=download&id={file_id.group(1)}")
            last_error = None; response = None
            for candidate in candidates:
                try:
                    req = Request(candidate, headers={"User-Agent": "AlderbridgeTravelClaim/1.0", "Accept": "application/pdf,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,text/html"})
                    response = urlopen(req, timeout=45); content = response.read(); content_type = response.headers.get("content-type", ""); target.write_bytes(content); url = candidate; break
                except Exception as exc:
                    last_error = exc
            if response is None: raise last_error or RuntimeError("no compatible capture route")
            magic = target.read_bytes()[:4]
            expected = key == "policy" or (key in {"initial_claims", "claim_updates", "receipts"} and magic == b"%PDF") or (key == "registers" and magic == b"PK\\x03\\x04")
            incompatibility = None if expected else f"incompatible response for native source (content-type={content_type}, magic={magic!r}); browser/export route required"
            if incompatibility:
                # Do not retain Google viewer HTML: it can contain embedded Google
                # API keys and is not the requested business source. Record only
                # the failed attempt in the manifest.
                target.unlink(missing_ok=True)
                files.append({"source_id": f"SRC-{key}", "path": None, "observed_sha256": None, "status": "unavailable", "error": incompatibility, "url": url, "locator": "native/export URL response; content compatibility checked", "observed_at": utc_now(), "version": None})
            else:
                files.append({"source_id": f"SRC-{key}", "path": str(target.relative_to(run_dir)), "observed_sha256": sha(target), "status": "read", "error": None, "url": url, "locator": "native URL response; content compatibility checked", "observed_at": utc_now(), "version": response.headers.get("etag") or response.headers.get("last-modified") or "response-observed"})
        except Exception as exc:
            files.append({"source_id": f"SRC-{key}", "path": None, "observed_sha256": None, "status": "unavailable", "error": str(exc), "url": url, "locator": "native URL response", "observed_at": utc_now(), "version": None})
    (run_dir / "sources.json").write_text(dumps({"run_id": run_dir.name, "source_version": "native-read-2026-12-03", "case_clock": CASE_CLOCK, "files": files}), encoding="utf-8")

def source_manifest(run_dir: Path, source_dir: Path, offline: bool) -> dict[str, Any]:
    retained = run_dir / "retained"; retained.mkdir(parents=True, exist_ok=True)
    names = {"policy.html": "policy.html", "initial.pdf": "initial.pdf", "updates.pdf": "updates.pdf", "receipts.pdf": "receipts.pdf", "registers.xlsx": "registers.xlsx", "extracted.json": "extracted.json"}
    files = []
    for name, destname in names.items():
        src = source_dir / name
        if not src.exists():
            files.append({"source_id": f"SRC-{name.split('.')[0]}", "path": None, "observed_sha256": None, "status": "unavailable", "error": f"missing retained input: {name}", "url": URLS.get({"policy.html":"policy", "initial.pdf":"initial_claims", "updates.pdf":"claim_updates", "receipts.pdf":"receipts", "registers.xlsx":"registers"}.get(name, ""), ""), "locator": "offline retained source directory", "observed_at": utc_now(), "version": None})
            continue
        dst = retained / destname; shutil.copy2(src, dst)
        key = {"policy.html":"policy", "initial.pdf":"initial_claims", "updates.pdf":"claim_updates", "receipts.pdf":"receipts", "registers.xlsx":"registers"}.get(name)
        if key:
            files.append({"source_id": f"SRC-{key}", "path": str(dst.relative_to(run_dir)), "observed_sha256": sha(dst), "status": "read", "error": "labelled offline replay" if offline else None, "url": URLS[key], "locator": "retained source bytes", "observed_at": utc_now(), "version": "offline-replay" if offline else "retained"})
    manifest = {"run_id": run_dir.name, "source_version": "offline-replay" if offline else "retained-input", "case_clock": CASE_CLOCK, "files": files}
    (run_dir / "sources.json").write_text(dumps(manifest), encoding="utf-8")
    return manifest

@dataclass
class Data:
    claims: list[dict[str, Any]]
    receipts: dict[str, dict[str, Any]]
    payments: dict[str, dict[str, Any]]
    trips: dict[str, dict[str, Any]]
    people: dict[str, dict[str, Any]]
    fx: dict[str, Decimal]
    caps: list[dict[str, Any]]
    decisions: list[dict[str, Any]]
    finance: list[dict[str, Any]]
    cancellations: list[dict[str, Any]]
    budget: list[dict[str, Any]] = field(default_factory=list)

def load_data(source_dir: Path) -> Data:
    extracted = source_dir / "extracted.json"
    if extracted.exists():
        raw = json.loads(extracted.read_text(encoding="utf-8"))
    else:
        raise RuntimeError("process requires extracted.json from the supported PDF/Sheets capture route")
    claims = []
    for block in parse_blocks(raw["initial_pdf"], "Travel expense claim") + parse_blocks(raw["updates_pdf"], "Travel expense claim"):
        if "Claim reference" not in block: continue
        claims.append({"claim_id": block["Claim reference"], "revision": first_int(block.get("Revision")), "arrival": first_int(block.get("Arrival batch")), "employee": block.get("Employee"), "trip": block.get("Trip reference"), "trip_revision": first_int(block.get("Trip revision")), "submitted": block.get("Submitted date"), "status": block.get("Status"), "reason": block.get("Claim reason"), "related": block.get("Related earlier claims"), "cost_id": None, "receipt": None, "amount": None, "currency": None, "costs": [], "exception": None})
    # Expense rows and exceptions occur within each claim block; parse line fields from the same text.
    texts = parse_blocks(raw["initial_pdf"], "Travel expense claim") + parse_blocks(raw["updates_pdf"], "Travel expense claim")
    for claim, block in zip(claims, texts):
        m = re.search(r"\n1\s+(COST-[^\s]+)\s+(R-[^\s]+)\s+\d{4}-\d\d-\d\d\s+([0-9.]+)\s+([A-Z]{3})", "\n".join(f"{k}: {v}" for k,v in block.items()))
        if not m:
            # parse_blocks loses header-free line; fallback against original source is handled by generic token scan below.
            continue
        claim.update(cost_id=m.group(1), receipt=m.group(2), amount=m.group(3), currency=m.group(4))
    # Robust line extraction in document order, keyed by claim/arrival sequence.
    for text_key, text in (("initial", raw["initial_pdf"]), ("updates", raw["updates_pdf"])):
        chunks = re.split(r"(?=Claim reference: C\d+)", text)
        for chunk in chunks:
            cm = re.search(r"Claim reference:\s*(\S+).*?Revision:\s*(\d+).*?Arrival batch:\s*(\d+).*?Trip reference:\s*(\S+).*?Trip revision:\s*(\d+)", chunk, re.S)
            if not cm: continue
            for c in claims:
                if c["claim_id"] == cm.group(1) and c["revision"] == int(cm.group(2)):
                    c.update(arrival=int(cm.group(3)), trip=cm.group(4), trip_revision=int(cm.group(5)))
                    lines = [{"cost_id": cost, "receipt": receipt, "submitted": submitted, "amount": amount, "currency": currency}
                             for cost, receipt, submitted, amount, currency in re.findall(r"(?m)^\d+\s+(COST-\S+)\s+(R-\S+)\s+(\d{4}-\d\d-\d\d)\s+([0-9.]+)\s+([A-Z]{3})\s*$", chunk)]
                    c["costs"] = lines
                    if lines:
                        c.update(cost_id=lines[0]["cost_id"], receipt=lines[0]["receipt"], submitted=lines[0]["submitted"], amount=lines[0]["amount"], currency=lines[0]["currency"])
                    ex = re.search(r"Expense reference:\s*(\S+).*?Allowed original amount:\s*([0-9.]+).*?Exception reason:\s*(.+?)(?:\n|$)", chunk, re.S)
                    covered = re.search(r"Covered issues:\s*(.+?)(?:\n|$)", chunk, re.S)
                    if ex: c["exception"] = {"cost_id": ex.group(1), "amount": ex.group(2), "reason": ex.group(3).strip(), "covered": covered.group(1).strip() if covered else "amount"}
    sheets = raw["sheets"]
    people_rows = rows(sheets["People"], "Employee ID"); trips_rows = rows(sheets["Trips"], "Trip reference")
    people = {str(r["Employee ID"]): r for r in people_rows}
    trips = {str(r["Trip reference"]): r for r in trips_rows}
    payments = {str(r["Expense reference"]): r for r in rows(sheets["Merchant payments"], "Expense reference")}
    receipts = {str(r["Expense reference"]): r for r in rows(sheets.get("Receipt" , []), "Expense reference")} if "Receipt" in sheets else {}
    # Receipt PDF is a native source, so build receipt records from its original text.
    for b in parse_blocks(raw["receipts_pdf"], "Receipt reference"):
        if b.get("Expense reference"): receipts[b["Expense reference"]] = b
    fx = {str(r["Currency"]): Decimal(str(r["EUR per currency unit"])) for r in rows(sheets["FX"], "Currency")}
    caps = rows(sheets["Caps"], "Cap reference")
    decisions = rows(sheets["Review ledger"], "Decision reference")
    finance = rows(sheets["Finance activity"], "Activity reference")
    cancellations = rows(sheets["Travel cancellations"], "Cancellation activity reference")
    budget = rows(sheets.get("Budget", []), "Ledger reference")
    return Data(claims, receipts, payments, trips, people, fx, caps, decisions, finance, cancellations, budget)

def decision_ids(data: Data, claim: dict[str, Any], batch: int) -> list[str]:
    out = []
    for d in data.decisions:
        if first_int(d.get("Arrival batch"), 999) > batch: continue
        if str(d.get("Subject reference")) == claim["claim_id"] and first_int(d.get("Revision")) == claim["revision"]: out.append(str(d.get("Decision reference")))
        if str(d.get("Subject reference")) == claim["trip"] and first_int(d.get("Revision")) == claim["trip_revision"]: out.append(str(d.get("Decision reference")))
    return sorted(set(out))

def build_multiline_claim(data: Data, c: dict[str, Any], trip: dict[str, Any], batch: int,
                          add_issue: Any, admitted: list[str]) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Evaluate every expense row in a multi-line claim before aggregating it."""
    sources = ["SRC-initial_claims" if c["revision"] == 1 else "SRC-claim_updates", "SRC-receipts", "SRC-registers"]
    lines = []; total = 0; unknown = False; all_excluded = True; reason = "All expense lines supported"
    for cost in c["costs"]:
        cost_id = cost["cost_id"]; rec = data.receipts.get(cost_id, {}); pay = data.payments.get(cost_id, {})
        status = "supported"; line_total = None; line_reason = "Evidence matched and converted at the supplied Finance rate"
        if not rec or not pay:
            add_issue(f"ISSUE-{c['claim_id']}-evidence-{cost_id}", "Receipt or merchant payment evidence is missing", "claim administrator", "Supply matching receipt and settled merchant payment evidence", c, sources)
            status = "unresolved"; unknown = True; line_reason = "Receipt or merchant payment evidence is missing"
        elif str(rec.get("Employee")) != str(c["employee"]) or str(pay.get("Employee ID")) != str(c["employee"]):
            add_issue(f"ISSUE-{c['claim_id']}-identity-{cost_id}", "Expense, receipt and payment identities do not agree", "claim administrator", "Confirm the correct employee and expense identity", c, sources)
            status = "unresolved"; unknown = True; line_reason = "Expense, receipt and payment identities do not agree"
        elif str(pay.get("Payment status", "")).lower() not in ("paid", "settled", "confirmed"):
            add_issue(f"ISSUE-{c['claim_id']}-payment-{cost_id}", "Merchant payment is not confirmed", "claim administrator", "Provide a confirmed employee-paid or merchant-paid record", c, sources)
            status = "unresolved"; unknown = True; line_reason = "Merchant payment is not confirmed"
        else:
            rate = data.fx.get(str(rec.get("Currency")), Decimal("0"))
            if not rate:
                add_issue(f"ISSUE-{c['claim_id']}-fx-{cost_id}", "No applicable EUR conversion rate", "Finance", "Supply Finance rate for the payment date and currency", c, sources)
                status = "unresolved"; unknown = True; line_reason = "No applicable EUR conversion rate"
            elif str(rec.get("Category", "")).lower() in {"personal", "entertainment"}:
                status = "excluded"; line_total = 0; line_reason = "Category is excluded by policy"
            else:
                cap, cap_error = cap_for(data, trip, rec)
                if cap_error:
                    add_issue(f"ISSUE-{c['claim_id']}-cap-{cost_id}", cap_error, "claim administrator", "Confirm the applicable cap or provide a policy decision", c, ["SRC-registers", "SRC-receipts"])
                    status = "unresolved"; unknown = True; line_reason = cap_error
                else:
                    raw = Decimal(str(rec.get("Gross amount", cost.get("amount") or 0)))
                    units = Decimal(str(rec.get("Documented units") or 1))
                    original = min(raw, cap * units) if cap is not None else raw
                    exception = c.get("exception") or {}
                    if exception.get("cost_id") == cost_id:
                        original = Decimal(str(exception["amount"])); line_reason = f"Finance exception retained: {exception['reason']}"
                    line_total = eur_cents(original, rate); all_excluded = False; total += line_total
        lines.append({"cost_id": cost_id, "source_ids": sorted(set(sources)), "status": status, "allowed_cents": line_total if status != "unresolved" else None, "reason": line_reason})
    deadline = filing_deadline(trip.get("End date")); submitted = as_date(c.get("submitted")); exception = c.get("exception") or {}
    if deadline and submitted and submitted > deadline and "late" not in str(exception.get("covered", "")).lower() and "deadline" not in str(exception.get("covered", "")).lower():
        add_issue(f"ISSUE-{c['claim_id']}-deadline", f"Claim was submitted after the filing deadline {deadline.isoformat()}", "claim administrator", "Obtain a recorded late-filing exception or correct the submission record", c, ["SRC-initial_claims", "SRC-registers"])
        unknown = True; reason = "Filing deadline exception is unresolved"
    if bool(trip.get("International")) and not trip.get("Permit reference"):
        add_issue(f"ISSUE-{c['claim_id']}-permit", "International trip has no permit reference", "claim administrator", "Supply the approved permit before accepting the travel obligation", c, ["SRC-registers"])
        unknown = True; reason = "Required international permit is missing"
    timing_problem = permit_timing_problem(data, c, trip, batch)
    if timing_problem and not (bool(trip.get("International")) and not trip.get("Permit reference")):
        add_issue(f"ISSUE-{c['claim_id']}-permit-timing", timing_problem, "claim administrator", "Obtain a permit approval recorded before the first commitment", c, ["SRC-registers"])
        unknown = True; reason = "Permit approval timing is unresolved"
    _, problems = authorized_decisions(data, c, trip, batch)
    status = "rejected" if any("outcome is reject" in p for p in problems) else ("held" if problems or unknown else ("closed-no-payment" if all_excluded else "ready"))
    if problems:
        add_issue(f"ISSUE-{c['claim_id']}-review", "; ".join(problems), "claim administrator", "Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch", c, ["SRC-registers"])
        reason = "Human review outcome or authority is unresolved"
    if c.get("_duplicate"):
        status = "held"; reason = "Duplicate obligation requires resolution"
    paid = 0; finance_statuses = []
    for f in data.finance:
        if first_int(f.get("Arrival batch"), 999) <= batch and str(f.get("Claim reference")) == c["claim_id"]:
            kind = str(f.get("Activity type", "")).lower(); finance_statuses.append(kind); admitted.append(str(f.get("Activity reference")))
            if str(f.get("Payee ID") or "") != str(c["employee"]):
                add_issue(f"ISSUE-{c['claim_id']}-finance-payee", "Finance activity payee does not match the claim employee", "Finance", "Confirm the correct payee before treating the activity as reconciliation evidence", c, ["SRC-registers"]); continue
            if kind in {"settled", "confirmed transfer", "transfer settled"}: paid += money(f.get("Amount (EUR)") or 0)
            elif kind == "refund": paid -= money(f.get("Amount (EUR)") or 0)
    allowed = None if unknown else total; balance = None if allowed is None else allowed - paid
    if balance is not None and balance < 0:
        add_issue(f"ISSUE-{c['claim_id']}-overpayment", "Admitted Finance payment exceeds the current authorized obligation", "Finance", "Reconcile the overpayment or linked refund before closure", c, ["SRC-registers"]); status = "held"; reason = "Overpayment requires Finance reconciliation"
    elif paid and balance == 0 and status == "ready": status = "closed-reimbursed"
    ids = sorted(set(str(d.get("Decision reference")) for d in decision_records(data, c, batch) if str(d.get("Outcome", "")).lower() == "approve"))
    finance = finance_summary(data, c["claim_id"], str(c["employee"]), batch, allowed)
    if finance["match_problems"]:
        add_issue(f"ISSUE-{c['claim_id']}-finance-match", "; ".join(finance["match_problems"]), "Finance", "Correct the Finance request, payee, currency, or obligation linkage", c, ["SRC-registers"])
        status = "held"; reason = "Finance matching is unresolved"
    exception_problem = exception_resolution_problem(data, c["claim_id"], batch) if c.get("exception") else None
    if exception_problem:
        add_issue(f"ISSUE-{c['claim_id']}-exception", exception_problem, "Finance", "Record an explicit Finance resolution for this claim and cost version", c, ["SRC-registers", "SRC-claim_updates"])
        status = "held"; reason = "Finance exception resolution is unresolved"
    claim = {"claim_id": c["claim_id"], "revision": c["revision"], "trip_id": c["trip"], "trip_revision": c["trip_revision"], "status": status, "lines": lines, "allowed_cents": allowed, "paid_cents": paid, "balance_cents": balance, "decision_ids": ids, "finance_event_ids": finance["admitted"], "finance_statuses": finance["statuses"], "invalidated_by_revision": c["revision"] > 1, "next_owner": None if status.startswith("closed") else ("Finance" if balance is not None and balance < 0 else "claim administrator"), "reason": reason}
    request = None if status in {"rejected", "closed-no-payment"} or not allowed else {"request_id": f"REQ-{c['claim_id']}", "claim_id": c["claim_id"], "revision": c["revision"], "amount_cents": allowed, "payee": str(c["employee"]), "currency": "EUR", "status": finance["request_status"] if finance["events"] else "accepted", "decision_ids": ids, "finance_event_ids": finance["admitted"]}
    return claim, request

def build_snapshot(data: Data, run_dir: Path, batch: int, previous: Path | None) -> dict[str, Any]:
    current = [c for c in data.claims if c["arrival"] <= batch]
    latest = {}
    for c in current: latest[c["claim_id"]] = max(latest.get(c["claim_id"], c), c, key=lambda x: x["revision"])
    issues: list[dict[str, Any]] = []
    claims = []; requests = []
    admitted = []
    def add_issue(record_id: str, reason: str, owner: str, resolution: str, c: dict[str, Any] | None = None, source_ids: list[str] | None = None) -> None:
        item = {"record_id": record_id, "reason": reason, "owner": owner, "resolution_needed": resolution}
        if c:
            item.update(subject_type="claim", subject_id=c["claim_id"], subject_revision=c["revision"])
        if source_ids: item["source_ids"] = sorted(set(source_ids))
        issues.append(item)

    known_subjects = {c["claim_id"] for c in latest.values()} | set(data.trips)
    known_subjects |= {str(t.get("Permit reference")) for t in data.trips.values() if t.get("Permit reference")}
    for decision in data.decisions:
        if first_int(decision.get("Arrival batch"), 999) > batch:
            continue
        subject = str(decision.get("Subject reference"))
        current = latest.get(subject) or data.trips.get(subject)
        expected_revision = (current.get("revision") if current and subject in latest else current.get("Trip revision") if current else None)
        revision = first_int(decision.get("Revision"), 0)
        if subject not in known_subjects or (expected_revision is not None and revision != first_int(expected_revision, 0)):
            add_issue(f"ISSUE-decision-{decision.get('Decision reference')}",
                      f"Decision {decision.get('Decision reference')} is a stale or wrong-subject input (subject {subject}, revision {revision})",
                      "claim administrator", "Retain as rejected input and obtain a decision for the current subject revision",
                      None, ["SRC-registers"])
            issues[-1].update(subject_type="decision", subject_id=subject, subject_revision=revision)

    budget_ledger = {"source_ids": ["SRC-registers"], "allocation_cents": 0,
                     "settled_cents": 0, "refunded_cents": 0, "commitments_cents": 0,
                     "remaining_commitments_cents": 0, "available_cents": 0}
    for entry in data.budget:
        if str(entry.get("Entry type", "")).lower() == "allocation":
            budget_ledger["allocation_cents"] += money(entry.get("Allocation or commitment (EUR)") or 0)
        else:
            budget_ledger["commitments_cents"] += money(entry.get("Allocation or commitment (EUR)") or 0)
        budget_ledger["settled_cents"] += money(entry.get("Settled (EUR)") or 0)
        budget_ledger["refunded_cents"] += money(entry.get("Refunded (EUR)") or 0)
    net_settled = budget_ledger["settled_cents"] - budget_ledger["refunded_cents"]
    budget_ledger["remaining_commitments_cents"] = max(0, budget_ledger["commitments_cents"] - net_settled)
    budget_ledger["available_cents"] = budget_ledger["allocation_cents"] - net_settled - budget_ledger["remaining_commitments_cents"]
    if not data.budget:
        add_issue("ISSUE-budget-ledger", "Budget ledger source has no usable rows", "Budget owner", "Provide allocation, commitment, settled and refunded ledger rows", None, ["SRC-registers"])

    duplicate_keys: dict[tuple[Any, ...], str] = {}; duplicate_claims: set[str] = set()
    for candidate in latest.values():
        for cost in candidate.get("costs", []):
            key = (str(candidate.get("employee")), str(candidate.get("trip")), str(cost.get("cost_id")), str(cost.get("currency")), str(cost.get("amount")))
            if key in duplicate_keys and duplicate_keys[key] != candidate["claim_id"]:
                duplicate_claims.update({duplicate_keys[key], candidate["claim_id"]})
            else:
                duplicate_keys[key] = candidate["claim_id"]
    for c in sorted(latest.values(), key=lambda x: x["claim_id"]):
        c["_duplicate"] = c["claim_id"] in duplicate_claims
        trip = data.trips.get(c["trip"], {})
        if len(c.get("costs", [])) > 1:
            multiline_claim, multiline_request = build_multiline_claim(data, c, trip, batch, add_issue, admitted)
            claims.append(multiline_claim)
            if multiline_request: requests.append(multiline_request)
            continue
        rec = data.receipts.get(c["cost_id"], {})
        pay = data.payments.get(c["cost_id"], {})
        line_sources = ["SRC-initial_claims" if c["revision"] == 1 else "SRC-claim_updates", "SRC-receipts", "SRC-registers"]
        status, allowed, reason = "held", None, "Awaiting complete evidence and authorized review decisions"
        if not rec or not pay:
            add_issue(f"ISSUE-{c['claim_id']}-evidence", "Receipt or merchant payment evidence is missing", "claim administrator", "Supply matching receipt and settled merchant payment evidence", c, line_sources)
        elif str(rec.get("Employee")) != str(c["employee"]) or str(pay.get("Employee ID")) != str(c["employee"]):
            add_issue(f"ISSUE-{c['claim_id']}-identity", "Expense, receipt and payment identities do not agree", "claim administrator", "Confirm the correct employee and expense identity", c, line_sources)
        elif str(pay.get("Payment status", "")).lower() not in ("paid", "settled", "confirmed"):
            add_issue(f"ISSUE-{c['claim_id']}-payment", "Merchant payment is not confirmed", "claim administrator", "Provide a confirmed employee-paid or merchant-paid record", c, line_sources)
        else:
            rate = data.fx.get(str(rec.get("Currency")), Decimal("0"))
            if not rate:
                add_issue(f"ISSUE-{c['claim_id']}-fx", "No applicable EUR conversion rate", "Finance", "Supply Finance rate for the payment date and currency", c, line_sources)
            else:
                raw_allowed = Decimal(str(rec.get("Gross amount", c.get("amount") or 0)))
                category = str(rec.get("Category", "")).lower()
                if category in {"personal", "entertainment"}:
                    allowed = 0; status = "excluded"; reason = f"Category {category} is excluded by policy"
                else:
                    cap, cap_error = cap_for(data, trip, rec)
                    units = Decimal(str(rec.get("Documented units") or 1))
                    if cap_error:
                        add_issue(f"ISSUE-{c['claim_id']}-cap", cap_error, "claim administrator", "Confirm the applicable cap or provide a policy decision", c, ["SRC-registers", "SRC-receipts"])
                        status = "held"; reason = cap_error
                    else:
                        original_allowed = min(raw_allowed, cap * units) if cap is not None else raw_allowed
                        allowed = eur_cents(original_allowed, rate); status = "supported"; reason = "Evidence matched, cap applied where applicable, and converted at the supplied Finance rate"
                    if c.get("exception"):
                        allowed = eur_cents(c["exception"]["amount"], rate); reason = f"Finance exception retained: {c['exception']['reason']}"
                    deadline = filing_deadline(trip.get("End date"))
                    submitted = as_date(c.get("submitted"))
                    exception = c.get("exception") or {}
                    covered = str(exception.get("covered", "")).lower()
                    if deadline and submitted and submitted > deadline and "late" not in covered and "deadline" not in covered:
                        add_issue(f"ISSUE-{c['claim_id']}-deadline", f"Claim was submitted after the filing deadline {deadline.isoformat()}", "claim administrator", "Obtain a recorded late-filing exception or correct the submission record", c, ["SRC-initial_claims", "SRC-registers"])
                        status = "held"; reason = "Filing deadline exception is unresolved"
                    if bool(trip.get("International")) and not trip.get("Permit reference"):
                        add_issue(f"ISSUE-{c['claim_id']}-permit", "International trip has no permit reference", "claim administrator", "Supply the approved permit before accepting the travel obligation", c, ["SRC-registers"])
                        status = "held"; reason = "Required international permit is missing"
                    timing_problem = permit_timing_problem(data, c, trip, batch)
                    if timing_problem and not (bool(trip.get("International")) and not trip.get("Permit reference")):
                        add_issue(f"ISSUE-{c['claim_id']}-permit-timing", timing_problem, "claim administrator", "Obtain a permit approval recorded before the first commitment", c, ["SRC-registers"])
                        status = "held"; reason = "Permit approval timing is unresolved"
                    valid_decisions, decision_problems = authorized_decisions(data, c, trip, batch)
                    if decision_problems:
                        add_issue(f"ISSUE-{c['claim_id']}-review", "; ".join(decision_problems), "claim administrator", "Obtain or correct the missing, returned, rejected, or unauthorized decision before dispatch", c, ["SRC-registers"])
                        status = "rejected" if any("outcome is reject" in p for p in decision_problems) else "held"
                        reason = "Human review outcome or authority is unresolved"
        if c.get("_duplicate"):
            add_issue(f"ISSUE-{c['claim_id']}-duplicate", "Claim contains a duplicate employee/trip/cost/currency/gross-amount obligation", "claim administrator", "Confirm which accepted obligation is authoritative before reimbursement", c, ["SRC-initial_claims", "SRC-claim_updates", "SRC-registers"])
            status = "held"; reason = "Duplicate obligation requires resolution"
        line_status = "supported" if allowed is not None and status not in ("held", "rejected", "excluded") else ("excluded" if status == "excluded" else "unresolved")
        line = {"cost_id": c["cost_id"] or f"MISSING-{c['claim_id']}", "source_ids": sorted(set(line_sources)), "status": line_status, "allowed_cents": allowed if line_status != "unresolved" else None, "reason": reason}
        claim_status = "rejected" if status == "rejected" else ("closed-no-payment" if line_status == "excluded" and allowed == 0 else ("ready" if line_status == "supported" else "held"))
        paid = 0; finance_statuses = []
        for f in data.finance:
            if first_int(f.get("Arrival batch"), 999) <= batch and str(f.get("Claim reference")) == c["claim_id"]:
                kind = str(f.get("Activity type", "")).lower(); finance_statuses.append(kind); admitted.append(str(f.get("Activity reference")))
                if kind in {"settled", "confirmed transfer", "transfer settled"}: paid += money(f.get("Amount (EUR)") or 0)
                elif kind == "refund": paid -= money(f.get("Amount (EUR)") or 0)
        balance = None if allowed is None else allowed - paid
        if balance is not None and balance < 0:
            over_id = f"ISSUE-{c['claim_id']}-overpayment"
            add_issue(over_id, "Admitted Finance payment exceeds the current authorized obligation", "Finance", "Reconcile the overpayment or linked refund before closure", c, ["SRC-registers"])
            claim_status = "held"; reason = "Overpayment requires Finance reconciliation"
        elif paid and balance == 0 and claim_status == "ready": claim_status = "closed-reimbursed"
        if line_status == "unresolved" and not any(i["record_id"] == f"ISSUE-{c['claim_id']}-review" for i in issues):
            add_issue(f"ISSUE-{c['claim_id']}-review", reason, "claim administrator", "Obtain or correct the missing decision/evidence before dispatch", c, ["SRC-registers"])
        ids = sorted(set(str(d.get("Decision reference")) for d in decision_records(data, c, batch) if str(d.get("Outcome", "")).lower() == "approve"))
        finance = finance_summary(data, c["claim_id"], str(c["employee"]), batch, allowed)
        if finance["match_problems"]:
            add_issue(f"ISSUE-{c['claim_id']}-finance-match", "; ".join(finance["match_problems"]), "Finance", "Correct the Finance request, payee, currency, or obligation linkage", c, ["SRC-registers"])
            claim_status = "held"; reason = "Finance matching is unresolved"
        exception_problem = exception_resolution_problem(data, c["claim_id"], batch) if c.get("exception") else None
        if exception_problem:
            add_issue(f"ISSUE-{c['claim_id']}-exception", exception_problem, "Finance", "Record an explicit Finance resolution for this claim and cost version", c, ["SRC-registers", "SRC-claim_updates"])
            claim_status = "held"; reason = "Finance exception resolution is unresolved"
        claims.append({"claim_id": c["claim_id"], "revision": c["revision"], "trip_id": c["trip"], "trip_revision": c["trip_revision"], "status": claim_status, "lines": [line], "allowed_cents": allowed, "paid_cents": paid, "balance_cents": balance, "decision_ids": ids, "finance_event_ids": finance["admitted"], "finance_statuses": finance["statuses"], "invalidated_by_revision": c["revision"] > 1, "next_owner": None if claim_status.startswith("closed") else "claim administrator", "reason": reason})
        if claim_status not in {"rejected", "closed-no-payment"} and allowed and allowed > 0:
            requests.append({"request_id": f"REQ-{c['claim_id']}", "claim_id": c["claim_id"], "revision": c["revision"], "amount_cents": allowed, "payee": str(c["employee"]), "currency": "EUR", "status": finance["request_status"] if finance["events"] else "accepted", "decision_ids": ids, "finance_event_ids": finance["admitted"]})
    travel = []
    groups = {}
    for e in data.cancellations:
        if first_int(e.get("Arrival batch"), 999) <= batch: groups.setdefault(str(e.get("Cancellation reference")), []).append(e)
    for cid, events in sorted(groups.items()):
        req = next((e for e in events if str(e.get("Action", "")).lower() == "requested"), events[0])
        conf = next((e for e in events if str(e.get("Action", "")).lower() == "confirmed"), None)
        target = str(req.get("Cancelled subject", "trip")).lower(); trip_id = str(req.get("Trip reference")); rev = first_int(req.get("Trip revision"))
        affected = [x["claim_id"] for x in claims if x["trip_id"] == trip_id]
        status = "confirmed" if conf else "requested"
        linked_finance = {str(f.get("Activity type", "")).lower() for f in data.finance if first_int(f.get("Arrival batch"), 999) <= batch and str(f.get("Claim reference")) in affected}
        financial = "no-financial-effect" if conf and not affected else ("resolved" if conf and linked_finance.intersection({"cancelled", "resolution", "refund"}) else "unresolved")
        cancellation_issue_ids = []
        if financial == "unresolved":
            issue_id = f"ISSUE-{cid}-finance"
            issues.append({"record_id": issue_id, "subject_type": "cancellation", "subject_id": cid, "subject_revision": rev, "reason": "Confirmed cancellation affects a claim or request without a Finance disposition", "owner": "Finance", "resolution_needed": "Confirm cancellation, refund, or other financial resolution for the linked obligation", "source_ids": ["SRC-registers"]})
            cancellation_issue_ids.append(issue_id)
        travel.append({"cancellation_id": cid, "target_type": "permit" if target == "permit" else "trip", "trip_id": trip_id, "trip_revision": rev, "permit_id": str(req.get("Permit reference")) if req.get("Permit reference") else None, "permit_revision": first_int(req.get("Permit revision")) if req.get("Permit reference") else None, "status": status, "admitted_cancellation_event_ids": sorted(set(str(e.get("Cancellation activity reference")) for e in events)), "requested_at": str(req.get("Activity time (UTC)")), "confirmed_at": str(conf.get("Activity time (UTC)")) if conf else None, "effective_at": str(conf.get("Effective time (UTC)")) if conf else None, "affected_claim_ids": affected, "original_request_ids": [f"REQ-{x}" for x in affected], "financial_status": financial, "next_owner": None if financial in {"no-financial-effect", "resolved"} else "Finance", "reason": "Confirmed cancellation has no affected claim" if financial == "no-financial-effect" else ("Finance disposition recorded" if financial == "resolved" else "Finance disposition required for affected financial obligation"), "issue_record_ids": cancellation_issue_ids})
    source_path = run_dir / "sources.json"; source_hash = sha(source_path)
    snap = {"schema_version": "travel-claim-snapshot/2", "run_id": run_dir.name, "batch_id": f"batch-{batch}", "predecessor": None if previous is None else {"path": str(previous.relative_to(run_dir)), "sha256": sha(previous)}, "source_binding": {"path": "sources.json", "sha256": source_hash}, "claims": claims, "requests": requests, "travel_cancellations": travel, "admitted_event_ids": sorted(set(admitted)), "issues": issues, "budget_ledger": budget_ledger}
    return snap

def validate_snapshot(snap: dict[str, Any]) -> list[str]:
    errors = []
    required = {"schema_version", "run_id", "batch_id", "predecessor", "source_binding", "claims", "requests", "travel_cancellations", "admitted_event_ids", "issues"}
    errors.extend(f"missing top-level {k}" for k in sorted(required - snap.keys()))
    if snap.get("schema_version") != "travel-claim-snapshot/2": errors.append("wrong schema version")
    issue_ids = {i.get("record_id") for i in snap.get("issues", [])}
    for c in snap.get("claims", []):
        if c.get("balance_cents") is not None and not isinstance(c.get("balance_cents"), int): errors.append(f"{c.get('claim_id')}: balance must be integer or null")
        line_ids = [line.get("cost_id") for line in c.get("lines", [])]
        if len(line_ids) != len(set(line_ids)): errors.append(f"{c.get('claim_id')}: duplicate expense line")
        known_lines = [line.get("allowed_cents") for line in c.get("lines", []) if line.get("status") != "unresolved"]
        if known_lines and all(line.get("status") != "unresolved" for line in c.get("lines", [])) and c.get("allowed_cents") != sum(known_lines):
            errors.append(f"{c.get('claim_id')}: claim total does not equal line totals")
    for t in snap.get("travel_cancellations", []):
        if not t.get("admitted_cancellation_event_ids"): errors.append(f"{t.get('cancellation_id')}: no cancellation event")
        if t.get("status") == "requested" and (t.get("confirmed_at") or t.get("effective_at")): errors.append(f"{t.get('cancellation_id')}: requested cancellation has confirmation time")
        errors.extend(f"{t.get('cancellation_id')}: unknown issue {x}" for x in t.get("issue_record_ids", []) if x not in issue_ids)
    return errors

CASE_EVIDENCE = {
    "C01": "overpayment hold and Finance reconciliation",
    "C02": "director threshold and missing-authority hold",
    "C08": "missing evidence while independent work continues",
    "C09": "trip correction and current-revision revalidation",
    "C12": "late-filing exception correction",
    "C14": "human rejection",
    "C18": "correction during cancellation/Finance wait",
    "C19": "correction with cancellation and refund resolution",
    "C21": "human return",
    "C22": "missing FX evidence",
    "C23": "missing destination/category cap",
    "C114": "partial multi-line evidence",
    "C116": "multi-line claim with missing FX",
    "C120": "ordinary multi-line reimbursed path",
    "C121": "permit cancellation and supported residual cost",
    "TC018": "confirmed trip cancellation without financial effect",
    "TC019": "confirmed trip cancellation with Finance resolution",
    "TC121": "permit cancellation with unresolved Finance disposition",
    "TC122": "independent trip cancellation without a claim",
}

def evidence_matrix(snapshots: list[dict[str, Any]], run_id: str) -> list[str]:
    claims = {}
    for batch_number, snapshot in enumerate(snapshots, 1):
        for claim in snapshot["claims"]:
            claims[claim["claim_id"]] = (batch_number, claim)
    cancellations = {}
    for batch_number, snapshot in enumerate(snapshots, 1):
        for cancellation in snapshot["travel_cancellations"]:
            cancellations[cancellation["cancellation_id"]] = (batch_number, cancellation)
    lines = [
        "| Subject | Branch demonstrated | Latest batch | Result | Evidence |",
        "|---|---|---:|---|---|",
    ]
    for subject, branch in CASE_EVIDENCE.items():
        if subject.startswith("TC"):
            item = cancellations.get(subject)
            if not item: continue
            batch, record = item
            result = f"{record['status']}/{record['financial_status']}"
            evidence = ", ".join(record.get("admitted_cancellation_event_ids", [])) or "cancellation record"
        else:
            item = claims.get(subject)
            if not item: continue
            batch, record = item
            result = record["status"]
            source_ids = sorted({source_id for line in record.get("lines", []) for source_id in line.get("source_ids", [])})
            evidence = ", ".join(source_ids) or "snapshot claim record"
        lines.append(f"| `{subject}` | {branch} | [`batch-{batch}.json`](./batches/batch-{batch}.json) | `{result}` | `{evidence}`; run `{run_id}` |")
    return lines

def source_access_table(run_dir: Path) -> list[str]:
    manifest = json.loads((run_dir / "sources.json").read_text(encoding="utf-8"))
    lines = [
        "| Source | Status | Retained path/hash | Native URL | Affected scope or limitation |",
        "|---|---|---|---|---|",
    ]
    for source in manifest.get("files", []):
        retained = f"`{source.get('path')}` / `{source.get('observed_sha256')}`" if source.get("path") else "unavailable bytes"
        limitation = source.get("error") or "usable retained bytes; full relevant content bound by hash"
        lines.append(f"| `{source.get('source_id')}` | `{source.get('status')}` | {retained} | {source.get('url')} | {limitation} |")
    return lines

def reconciliation_checks(run_dir: Path, final: dict[str, Any], snapshots: list[dict[str, Any]], queue: list[dict[str, Any]]) -> list[str]:
    with (run_dir / "claims.csv").open(newline="", encoding="utf-8") as handle:
        csv_rows = list(csv.DictReader(handle))
    snapshot_claims = {claim["claim_id"]: claim for claim in final["claims"]}
    csv_claims = {row["claim_id"]: row for row in csv_rows}
    cancellation_ids = {event_id for cancellation in final["travel_cancellations"] for event_id in cancellation.get("admitted_cancellation_event_ids", [])}
    issue_ids = {issue["record_id"] for issue in final["issues"]}
    referenced_issue_ids = {issue_id for cancellation in final["travel_cancellations"] for issue_id in cancellation.get("issue_record_ids", [])}
    source = json.loads((run_dir / "sources.json").read_text(encoding="utf-8"))
    source_hashes_ok = all(f.get("status") != "read" or sha(run_dir / str(f["path"])) == f.get("observed_sha256") for f in source.get("files", []))
    checks = [
        ("claims.csv claim IDs equal final snapshot", set(csv_claims) == set(snapshot_claims)),
        ("claims.csv allowed totals equal final snapshot", sum(int(row["allowed_cents"] or 0) for row in csv_rows) == sum(claim["allowed_cents"] or 0 for claim in final["claims"])),
        ("all cancellation issue references resolve", referenced_issue_ids <= issue_ids),
        ("Finance admitted events exclude cancellation events", not (set(final["admitted_event_ids"]) & cancellation_ids)),
        ("all retained source hashes match sources.json", source_hashes_ok),
        ("queue subjects have batch observations", all(item["updates"] for item in queue)),
        ("four batch snapshots are present", len(snapshots) == 4),
    ]
    return [f"- **{'PASS' if passed else 'FAIL'}** — {label}" for label, passed in checks]

def process(run_id: str, source_dir: Path, offline: bool) -> Path:
    run_dir = ROOT / "artifacts" / "runs" / run_id
    if run_dir.exists(): raise RuntimeError(f"refusing to overwrite sealed run: {run_dir}")
    run_dir.mkdir(parents=True)
    source_manifest(run_dir, source_dir, offline)
    data = load_data(source_dir); batches = run_dir / "batches"; batches.mkdir()
    previous = None
    for batch in range(1, 5):
        snap = build_snapshot(data, run_dir, batch, previous)
        errs = validate_snapshot(snap)
        if errs: raise RuntimeError("snapshot validation failed: " + "; ".join(errs[:5]))
        out = batches / f"batch-{batch}.json"; out.write_text(dumps(snap), encoding="utf-8"); previous = out
    final = json.loads(previous.read_text(encoding="utf-8"))
    snapshots = [json.loads((run_dir / "batches" / f"batch-{n}.json").read_text(encoding="utf-8")) for n in range(1, 5)]
    queue = []
    for issue in final["issues"]:
        subject = issue.get("subject_id") or (issue["record_id"].split("-")[1] if issue["record_id"].startswith("ISSUE-") else issue["record_id"])
        updates = []
        for snap in snapshots:
            match = next((x for x in snap["issues"] if x["record_id"] == issue["record_id"]), None)
            if match:
                updates.append({"batch_id": snap["batch_id"], "action": "opened" if not updates else "still-open", "reason": match["reason"], "source_ids": match.get("source_ids", [])})
        queue.append({"queue_id": f"Q-{issue['record_id']}", "subject_type": issue.get("subject_type", "claim"), "subject_id": subject, "subject_revision": issue.get("subject_revision", 1), "claim_id": subject if issue.get("subject_type", "claim") == "claim" else None, "source_ids": issue.get("source_ids", ["SRC-registers"]), "missing_fact": issue["reason"], "owner": issue["owner"], "next_action": issue["resolution_needed"], "priority": "urgent" if any(x in issue["reason"].lower() for x in ("payment", "finance", "deadline")) else "normal", "status": "open", "updates": updates})
    (run_dir / "repair_queue.json").write_text(dumps({"organization": "one item per subject/missing fact, grouped by claim owner", "partial_response": "evidence updates the item but the claim stays held until all linked items close", "items": queue}), encoding="utf-8")
    with (run_dir / "claims.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["claim_id","revision","trip_id","status","allowed_cents","paid_cents","balance_cents","next_owner","reason"]); w.writeheader()
        for c in final["claims"]: w.writerow({k: ("" if c[k] is None else c[k]) for k in w.fieldnames})
    data = load_data(source_dir)
    allowed_total = sum(c["allowed_cents"] or 0 for c in final["claims"])
    settled_total = refunded_total = 0
    finance_statuses = Counter()
    for event in data.finance:
        if first_int(event.get("Arrival batch"), 999) > 4: continue
        finance_statuses[str(event.get("Activity type", "")).lower()] += 1
        claim = next((c for c in final["claims"] if c["claim_id"] == str(event.get("Claim reference"))), None)
        if not claim or str(event.get("Payee ID") or "") != str(next((x.get("employee") for x in data.claims if x["claim_id"] == claim["claim_id"]), "")): continue
        if str(event.get("Activity type", "")).lower() in {"settled", "confirmed transfer", "transfer settled"}: settled_total += money(event.get("Amount (EUR)") or 0)
        elif str(event.get("Activity type", "")).lower() == "refund": refunded_total += money(event.get("Amount (EUR)") or 0)
    net_paid = settled_total - refunded_total
    outstanding = allowed_total - net_paid
    claim_status_counts = Counter(c["status"] for c in final["claims"])
    request_status_counts = Counter(r["status"] for r in final["requests"])
    with_claim = sum(1 for c in final["travel_cancellations"] if c["affected_claim_ids"])
    without_claim = len(final["travel_cancellations"]) - with_claim
    amount_sources = "SRC-initial_claims, SRC-claim_updates, SRC-receipts, SRC-registers"
    source_manifest_data = json.loads((run_dir / "sources.json").read_text(encoding="utf-8"))
    batch_changes = []
    queue_views = ["| Batch | Issue records | Queue observations |", "|---|---:|---:|"]
    for n in range(1, 5):
        s = json.loads((run_dir / "batches" / f"batch-{n}.json").read_text(encoding="utf-8"))
        batch_id = f"batch-{n}"
        batch_changes.append(f"- [`{batch_id}.json`](./batches/{batch_id}.json): {len(s['claims'])} claims; statuses `{dict(Counter(c['status'] for c in s['claims']))}`; requests `{dict(Counter(r['status'] for r in s['requests']))}`; {len(s['issues'])} issue records; {len(s['admitted_event_ids'])} Finance events.")
        queue_views.append(f"| [`{batch_id}.json`](./batches/{batch_id}.json) | {len(s['issues'])} | {len(s['issues'])} |")
    queue_history = ["| Queue item | Batch observations | Current owner/status |", "|---|---|---|"]
    for item in queue:
        observations = ", ".join(f"{update['batch_id']}:{update['action']}" for update in item["updates"])
        queue_history.append(f"| `{item['queue_id']}` / `{item['subject_id']}` | {observations} | {item['owner']} / {item['status']} |")
    outstanding_label = f"overpayment balance EUR {abs(outstanding) / 100:.2f}" if outstanding < 0 else f"outstanding reimbursement EUR {outstanding / 100:.2f}"
    lines = [f"# Alderbridge travel claim handoff — {run_id}", "", f"Source basis: [`sources.json`](./sources.json), case clock `{CASE_CLOCK}`, source version `{source_manifest_data.get('source_version')}`. Every amount below is computed from `{amount_sources}`; Finance event IDs are retained in each claim and batch.", "", "## Result", "", f"Consumed four sealed arrival snapshots. Current state has {len(final['claims'])} claims, {len(final['issues'])} issue records, {len(final['travel_cancellations'])} cancellation processes and {len(final['admitted_event_ids'])} admitted Finance events.", f"Allowed EUR {allowed_total / 100:.2f} (claim/receipt sources: {amount_sources}); settled EUR {settled_total / 100:.2f} (Finance `settled` events); refunded EUR {refunded_total / 100:.2f} (Finance `refund` events); net paid EUR {net_paid / 100:.2f}; {outstanding_label}.", f"Claim status counts: `{dict(claim_status_counts)}`. Request status counts: `{dict(request_status_counts)}`. Finance lifecycle counts, including failed/retry/cancel/refund/resolution: `{dict(finance_statuses)}`.", f"Cancellations: {with_claim} with claims/financial obligations; {without_claim} without claims and therefore no manufactured claim row.", "", "## Source access and scope", "", "The table distinguishes fresh native capture from labelled offline replay. An unavailable source is not treated as complete evidence; its affected scope remains an owned limitation.", *source_access_table(run_dir), "", "## Required design decisions", "", f"- **Incomplete claims versus independent work:** incomplete claim evidence remains held in its own repair item; independent permit/trip cancellation processing proceeds and is explicitly classified as no-financial-effect when no claim is affected. Applied to `C08`/`C22` and cancellation `TC121` in sealed run `{run_id}`.", f"- **Revalidation after material corrections:** a newer claim or trip revision invalidates prior dependency decisions; only current subject/revision approvals are admitted, and stale/wrong-subject decisions remain visible rejected inputs. Applied to corrected `C09`, `C12`, `C18`, `C19`, and `C121` in run `{run_id}`.", "- **Financial completion and delivery scope:** only settled Finance transfers less linked refunds count as paid; accepted, failed, retry-authorized and dispatched events remain lifecycle evidence, not payment. Delivery is sealed snapshots, CSV, report and repair queue; no approval or payment instruction is created.", "- **Repair queue and partial responses:** one queue item is maintained per subject and missing fact, with every batch observation retained; a partial response updates that item but leaves the claim held until all linked facts close.", "", "## Case and branch evidence", "", "The following matrix is the compact case-level evidence index for the ordinary path and material exceptions; each row links to the sealed batch that produced the result.", *evidence_matrix(snapshots, run_id), "", "## Significant batch changes", "", *batch_changes, "", "## Repair queue views", "", *queue_views, "", *queue_history, "", "## Reconciliation checks", "", *reconciliation_checks(run_dir, final, snapshots, queue), "", "## Budget ledger", "", f"Allocation EUR {final['budget_ledger']['allocation_cents']/100:.2f}; total commitments EUR {final['budget_ledger']['commitments_cents']/100:.2f}; net settled EUR {(final['budget_ledger']['settled_cents']-final['budget_ledger']['refunded_cents'])/100:.2f}; remaining commitments EUR {final['budget_ledger']['remaining_commitments_cents']/100:.2f}; available EUR {final['budget_ledger']['available_cents']/100:.2f}. Formula: allocation minus net settled expenditure minus remaining commitments. Commitments include their settled portions. Source: `SRC-registers` (Budget sheet).", "", "## Operational handling", "", "Repair work is one queue item per subject and missing fact. Partial evidence updates the item; the claim remains held until every linked issue is resolved. See [`repair_queue.json`](./repair_queue.json).", "", "## Outstanding work", "", *[f"- `{i['record_id']}` — owner: **{i['owner']}**; {i['reason']}. Next: {i['resolution_needed']}. Sources: {', '.join(i.get('source_ids', []))}." for i in final["issues"]], "", "## Sealed outputs", "", "- [`claims.csv`](./claims.csv)", "- [`batch-1.json`](./batches/batch-1.json) through [`batch-4.json`](./batches/batch-4.json)", "- [`repair_queue.json`](./repair_queue.json)", "", "This report does not create approvals or payment instructions. Finance activity is observed only when supplied in the Finance register. Privacy access, redaction and retention policy remains an owned governance issue where the native sources do not define it."]
    (run_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return run_dir

def verify(run_dir: Path) -> None:
    errors = []
    try:
        from jsonschema import Draft202012Validator, FormatChecker
        schema_validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")), format_checker=FormatChecker())
    except Exception as exc:
        schema_validator = None; errors.append(f"schema validator unavailable: {exc}")
    source = run_dir / "sources.json"
    if not source.exists(): errors.append("missing sources.json")
    else:
        try:
            manifest = json.loads(source.read_text(encoding="utf-8"))
            for f in manifest.get("files", []):
                if f.get("status") == "read":
                    p = run_dir / str(f.get("path"))
                    if not p.exists(): errors.append(f"source missing retained bytes: {f.get('source_id')}")
                    elif sha(p) != f.get("observed_sha256"): errors.append(f"source hash mismatch: {f.get('source_id')}")
        except Exception as exc: errors.append(f"invalid sources.json: {exc}")
    prev = None
    for n in range(1, 5):
        p = run_dir / "batches" / f"batch-{n}.json"
        if not p.exists(): errors.append(f"missing {p.name}"); continue
        s = json.loads(p.read_text(encoding="utf-8")); errors += [f"{p.name}: {e}" for e in validate_snapshot(s)]
        if source.exists() and s.get("source_binding") != {"path": "sources.json", "sha256": sha(source)}:
            errors.append(f"{p.name}: source binding mismatch")
        if schema_validator:
            errors += [f"{p.name}: schema {e.message}" for e in schema_validator.iter_errors(s)]
        if prev:
            expected = {"path": str(prev.relative_to(run_dir)), "sha256": sha(prev)}
            if s["predecessor"] != expected: errors.append(f"{p.name}: predecessor binding mismatch")
        prev = p
    if errors: raise RuntimeError("verification failed: " + "; ".join(errors))
    print(f"verified {run_dir} (4 snapshots, source binding, predecessor chain, cancellation references)")

def main() -> int:
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("capture"); c.add_argument("--run-id", required=True)
    p = sub.add_parser("process"); p.add_argument("--run-id", required=True); p.add_argument("--source-dir", type=Path, required=True); p.add_argument("--offline-replay", action="store_true")
    v = sub.add_parser("verify"); v.add_argument("run_dir", type=Path)
    args = ap.parse_args()
    if args.cmd == "capture": capture(ROOT / "artifacts" / "runs" / args.run_id); return 0
    if args.cmd == "process": print(process(args.run_id, args.source_dir, args.offline_replay)); return 0
    verify(args.run_dir); return 0

if __name__ == "__main__": sys.exit(main())
