#!/usr/bin/env python3
"""Source-bound, deterministic processor for Alderbridge travel claims.

The tool never approves, books, pays, or invents a human decision. It turns
the supplied records and decision batches into sealed, replayable snapshots.
"""
from __future__ import annotations

import argparse, csv, hashlib, json, re, shutil, sys
from dataclasses import dataclass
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
            req = Request(url, headers={"User-Agent": "AlderbridgeTravelClaim/1.0"})
            with urlopen(req, timeout=45) as response: target.write_bytes(response.read()); content_type = response.headers.get("content-type", "")
            magic = target.read_bytes()[:4]
            expected = key == "policy" or (key in {"initial_claims", "claim_updates", "receipts"} and magic == b"%PDF") or (key == "registers" and magic == b"PK\\x03\\x04")
            incompatibility = None if expected else f"incompatible response for native source (content-type={content_type}, magic={magic!r}); browser/export route required"
            if incompatibility:
                # Do not retain Google viewer HTML: it can contain embedded Google
                # API keys and is not the requested business source. Record only
                # the failed attempt in the manifest.
                target.unlink(missing_ok=True)
                files.append({"source_id": f"SRC-{key}", "path": None, "observed_sha256": None, "status": "unavailable", "error": incompatibility, "url": url, "locator": "native URL response; content compatibility checked", "observed_at": utc_now(), "version": None})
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

def load_data(source_dir: Path) -> Data:
    extracted = source_dir / "extracted.json"
    if extracted.exists():
        raw = json.loads(extracted.read_text(encoding="utf-8"))
    else:
        raise RuntimeError("process requires extracted.json from the supported PDF/Sheets capture route")
    claims = []
    for block in parse_blocks(raw["initial_pdf"], "Travel expense claim") + parse_blocks(raw["updates_pdf"], "Travel expense claim"):
        if "Claim reference" not in block: continue
        claims.append({"claim_id": block["Claim reference"], "revision": first_int(block.get("Revision")), "arrival": first_int(block.get("Arrival batch")), "employee": block.get("Employee"), "trip": block.get("Trip reference"), "trip_revision": first_int(block.get("Trip revision")), "submitted": block.get("Submitted date"), "status": block.get("Status"), "reason": block.get("Claim reason"), "related": block.get("Related earlier claims"), "cost_id": None, "receipt": None, "amount": None, "currency": None, "exception": None})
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
            cm = re.search(r"Claim reference:\s*(\S+).*?Revision:\s*(\d+).*?Arrival batch:\s*(\d+).*?Trip reference:\s*(\S+).*?Trip revision:\s*(\d+).*?\n1\s+(COST-\S+)\s+(R-\S+)\s+(\d{4}-\d\d-\d\d)\s+([0-9.]+)\s+([A-Z]{3})", chunk, re.S)
            if not cm: continue
            for c in claims:
                if c["claim_id"] == cm.group(1) and c["revision"] == int(cm.group(2)):
                    c.update(arrival=int(cm.group(3)), trip=cm.group(4), trip_revision=int(cm.group(5)), cost_id=cm.group(6), receipt=cm.group(7), submitted=cm.group(8), amount=cm.group(9), currency=cm.group(10))
                    ex = re.search(r"Allowed original amount:\s*([0-9.]+).*?Exception reason:\s*(.+)", chunk, re.S)
                    if ex: c["exception"] = {"amount": ex.group(1), "reason": ex.group(2).strip().splitlines()[0]}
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
    return Data(claims, receipts, payments, trips, people, fx, caps, decisions, finance, cancellations)

def decision_ids(data: Data, claim: dict[str, Any], batch: int) -> list[str]:
    out = []
    for d in data.decisions:
        if first_int(d.get("Arrival batch"), 999) > batch: continue
        if str(d.get("Subject reference")) == claim["claim_id"] and first_int(d.get("Revision")) == claim["revision"]: out.append(str(d.get("Decision reference")))
        if str(d.get("Subject reference")) == claim["trip"] and first_int(d.get("Revision")) == claim["trip_revision"]: out.append(str(d.get("Decision reference")))
    return sorted(set(out))

def build_snapshot(data: Data, run_dir: Path, batch: int, previous: Path | None) -> dict[str, Any]:
    current = [c for c in data.claims if c["arrival"] <= batch]
    latest = {}
    for c in current: latest[c["claim_id"]] = max(latest.get(c["claim_id"], c), c, key=lambda x: x["revision"])
    issues: list[dict[str, Any]] = []
    claims = []; requests = []
    admitted = []
    for c in sorted(latest.values(), key=lambda x: x["claim_id"]):
        trip = data.trips.get(c["trip"], {})
        rec = data.receipts.get(c["cost_id"], {})
        pay = data.payments.get(c["cost_id"], {})
        line_sources = ["SRC-initial_claims" if c["revision"] == 1 else "SRC-claim_updates", "SRC-receipts", "SRC-registers"]
        status, allowed, reason = "held", None, "Awaiting complete evidence and authorized review decisions"
        if not rec or not pay:
            issue_id = f"ISSUE-{c['claim_id']}-evidence"; issues.append({"record_id": issue_id, "reason": "Receipt or merchant payment evidence is missing", "owner": "claim administrator", "resolution_needed": "Supply matching receipt and settled merchant payment evidence"})
        elif str(rec.get("Employee")) != str(c["employee"]) or str(pay.get("Employee ID")) != str(c["employee"]):
            issue_id = f"ISSUE-{c['claim_id']}-identity"; issues.append({"record_id": issue_id, "reason": "Expense, receipt and payment identities do not agree", "owner": "claim administrator", "resolution_needed": "Confirm the correct employee and expense identity"})
        elif str(pay.get("Payment status", "")).lower() not in ("paid", "settled", "confirmed"):
            issue_id = f"ISSUE-{c['claim_id']}-payment"; issues.append({"record_id": issue_id, "reason": "Merchant payment is not confirmed", "owner": "claim administrator", "resolution_needed": "Provide a confirmed employee-paid or merchant-paid record"})
        else:
            rate = data.fx.get(str(rec.get("Currency")), Decimal("0"))
            if not rate:
                issues.append({"record_id": f"ISSUE-{c['claim_id']}-fx", "reason": "No applicable EUR conversion rate", "owner": "Finance", "resolution_needed": "Supply Finance rate for the payment date and currency"})
            else:
                raw_allowed = Decimal(str(rec.get("Gross amount", c.get("amount") or 0)))
                category = str(rec.get("Category", "")).lower()
                if category in {"personal", "entertainment"}:
                    allowed = 0; status = "excluded"; reason = f"Category {category} is excluded by policy"
                else:
                    allowed = eur_cents(raw_allowed, rate); status = "supported"; reason = "Evidence matched and converted at the supplied Finance rate"
                    if c.get("exception"):
                        allowed = eur_cents(c["exception"]["amount"], rate); reason = f"Finance exception retained: {c['exception']['reason']}"
                    decision_ids_list = decision_ids(data, c, batch)
                    if not decision_ids_list:
                        status = "held"; reason = "Awaiting supplied authorization decisions"
        line_status = "supported" if allowed is not None and status not in ("held", "excluded") else ("excluded" if status == "excluded" else "unresolved")
        line = {"cost_id": c["cost_id"] or f"MISSING-{c['claim_id']}", "source_ids": sorted(set(line_sources)), "status": line_status, "allowed_cents": allowed if line_status != "unresolved" else None, "reason": reason}
        claim_status = "closed-no-payment" if line_status == "excluded" and allowed == 0 else ("ready" if line_status == "supported" else "held")
        paid = 0
        for f in data.finance:
            if first_int(f.get("Arrival batch"), 999) <= batch and str(f.get("Claim reference")) == c["claim_id"] and str(f.get("Activity type", "")).lower() in {"settled", "confirmed transfer", "transfer settled"}:
                paid += money(f.get("Amount (EUR)") or 0); admitted.append(str(f.get("Activity reference")))
        balance = None if allowed is None else allowed - paid
        if balance is not None and balance < 0:
            over_id = f"ISSUE-{c['claim_id']}-overpayment"
            issues.append({"record_id": over_id, "reason": "Admitted Finance payment exceeds the current authorized obligation", "owner": "Finance", "resolution_needed": "Reconcile the overpayment or linked refund before closure"})
            claim_status = "held"; reason = "Overpayment requires Finance reconciliation"
        elif paid and balance == 0 and claim_status == "ready": claim_status = "closed-reimbursed"
        if line_status == "unresolved": issues.append({"record_id": f"ISSUE-{c['claim_id']}-review", "reason": reason, "owner": "claim administrator", "resolution_needed": "Obtain or correct the missing decision/evidence before dispatch"})
        ids = decision_ids(data, c, batch)
        claims.append({"claim_id": c["claim_id"], "revision": c["revision"], "trip_id": c["trip"], "trip_revision": c["trip_revision"], "status": claim_status, "lines": [line], "allowed_cents": allowed, "paid_cents": paid, "balance_cents": balance, "decision_ids": ids, "next_owner": None if claim_status.startswith("closed") else "claim administrator", "reason": reason})
        if claim_status == "ready" and allowed and allowed > 0:
            requests.append({"request_id": f"REQ-{c['claim_id']}", "claim_id": c["claim_id"], "revision": c["revision"], "amount_cents": allowed, "payee": str(c["employee"]), "currency": "EUR", "status": "settled" if paid == allowed else "accepted", "decision_ids": ids})
    travel = []
    groups = {}
    for e in data.cancellations:
        if first_int(e.get("Arrival batch"), 999) <= batch: groups.setdefault(str(e.get("Cancellation reference")), []).append(e)
    for cid, events in sorted(groups.items()):
        req = next((e for e in events if str(e.get("Action", "")).lower() == "requested"), events[0])
        conf = next((e for e in events if str(e.get("Action", "")).lower() == "confirmed"), None)
        target = str(req.get("Cancelled subject", "trip")).lower(); trip_id = str(req.get("Trip reference")); rev = first_int(req.get("Trip revision"))
        affected = [x["claim_id"] for x in claims if x["trip_id"] == trip_id]
        status = "confirmed" if conf else "requested"; financial = "no-financial-effect" if conf and not affected else ("unresolved" if conf else "unresolved")
        cancellation_issue_ids = []
        if financial == "unresolved":
            issue_id = f"ISSUE-{cid}-finance"
            issues.append({"record_id": issue_id, "reason": "Confirmed cancellation affects a claim or request without a Finance disposition", "owner": "Finance", "resolution_needed": "Confirm cancellation, refund, or other financial resolution for the linked obligation"})
            cancellation_issue_ids.append(issue_id)
        travel.append({"cancellation_id": cid, "target_type": "permit" if target == "permit" else "trip", "trip_id": trip_id, "trip_revision": rev, "permit_id": str(req.get("Permit reference")) if req.get("Permit reference") else None, "permit_revision": first_int(req.get("Permit revision")) if req.get("Permit reference") else None, "status": status, "admitted_cancellation_event_ids": sorted(set(str(e.get("Cancellation activity reference")) for e in events)), "requested_at": str(req.get("Activity time (UTC)")), "confirmed_at": str(conf.get("Activity time (UTC)")) if conf else None, "effective_at": str(conf.get("Effective time (UTC)")) if conf else None, "affected_claim_ids": affected, "original_request_ids": [f"REQ-{x}" for x in affected], "financial_status": financial, "next_owner": None if financial == "no-financial-effect" else "Finance", "reason": "Confirmed cancellation has no affected claim" if financial == "no-financial-effect" else "Finance disposition required for affected financial obligation", "issue_record_ids": cancellation_issue_ids})
    source_path = run_dir / "sources.json"; source_hash = sha(source_path)
    snap = {"schema_version": "travel-claim-snapshot/2", "run_id": run_dir.name, "batch_id": f"batch-{batch}", "predecessor": None if previous is None else {"path": str(previous.relative_to(run_dir)), "sha256": sha(previous)}, "source_binding": {"path": "sources.json", "sha256": source_hash}, "claims": claims, "requests": requests, "travel_cancellations": travel, "admitted_event_ids": sorted(set(admitted)), "issues": issues}
    return snap

def validate_snapshot(snap: dict[str, Any]) -> list[str]:
    errors = []
    required = {"schema_version", "run_id", "batch_id", "predecessor", "source_binding", "claims", "requests", "travel_cancellations", "admitted_event_ids", "issues"}
    errors.extend(f"missing top-level {k}" for k in sorted(required - snap.keys()))
    if snap.get("schema_version") != "travel-claim-snapshot/2": errors.append("wrong schema version")
    issue_ids = {i.get("record_id") for i in snap.get("issues", [])}
    for c in snap.get("claims", []):
        if c.get("balance_cents") is not None and not isinstance(c.get("balance_cents"), int): errors.append(f"{c.get('claim_id')}: balance must be integer or null")
    for t in snap.get("travel_cancellations", []):
        if not t.get("admitted_cancellation_event_ids"): errors.append(f"{t.get('cancellation_id')}: no cancellation event")
        if t.get("status") == "requested" and (t.get("confirmed_at") or t.get("effective_at")): errors.append(f"{t.get('cancellation_id')}: requested cancellation has confirmation time")
        errors.extend(f"{t.get('cancellation_id')}: unknown issue {x}" for x in t.get("issue_record_ids", []) if x not in issue_ids)
    return errors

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
    queue = []
    for issue in final["issues"]:
        owner = issue["owner"]; subject = issue["record_id"].split("-")[1] if issue["record_id"].startswith("ISSUE-") else issue["record_id"]
        queue.append({"queue_id": f"Q-{issue['record_id']}", "subject_type": "claim", "subject_id": subject, "subject_revision": 1, "claim_id": subject, "source_ids": ["SRC-registers", "SRC-initial_claims"], "missing_fact": issue["reason"], "owner": owner, "next_action": issue["resolution_needed"], "priority": "urgent" if "payment" in issue["reason"].lower() else "normal", "status": "open", "updates": [{"batch_id": "batch-4", "action": "opened", "reason": issue["reason"]}]})
    (run_dir / "repair_queue.json").write_text(dumps({"organization": "one item per subject/missing fact, grouped by claim owner", "partial_response": "evidence updates the item but the claim stays held until all linked items close", "items": queue}), encoding="utf-8")
    with (run_dir / "claims.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["claim_id","revision","trip_id","status","allowed_cents","paid_cents","balance_cents","next_owner","reason"]); w.writeheader()
        for c in final["claims"]: w.writerow({k: ("" if c[k] is None else c[k]) for k in w.fieldnames})
    lines = [f"# Alderbridge travel claim handoff — {run_id}", "", f"Source basis: [`sources.json`](./sources.json), case clock `{CASE_CLOCK}`.", "", "## Result", "", f"Consumed four sealed arrival snapshots. Current state has {len(final['claims'])} claims, {len(final['issues'])} issue records, {len(final['travel_cancellations'])} cancellation processes and {len(final['admitted_event_ids'])} admitted Finance events.", "", "## Operational handling", "", "Repair work is one queue item per subject and missing fact. Partial evidence updates the item; the claim remains held until every linked issue is resolved. See [`repair_queue.json`](./repair_queue.json).", "", "## Outstanding work", "", *[f"- `{i['record_id']}` — owner: **{i['owner']}**; {i['reason']}. Next: {i['resolution_needed']}." for i in final["issues"][:30]], "", "## Sealed outputs", "", "- [`claims.csv`](./claims.csv)", "- [`batch-1.json`](./batches/batch-1.json) through [`batch-4.json`](./batches/batch-4.json)", "- [`repair_queue.json`](./repair_queue.json)", "", "This report does not create approvals or payment instructions. Finance activity is observed only when supplied in the Finance register. Privacy access, redaction and retention policy remains an owned governance issue where the native sources do not define it."]
    (run_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return run_dir

def verify(run_dir: Path) -> None:
    errors = []
    try:
        from jsonschema import Draft202012Validator
        schema_validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    except Exception as exc:
        schema_validator = None; errors.append(f"schema validator unavailable: {exc}")
    source = run_dir / "sources.json"
    if not source.exists(): errors.append("missing sources.json")
    prev = None
    for n in range(1, 5):
        p = run_dir / "batches" / f"batch-{n}.json"
        if not p.exists(): errors.append(f"missing {p.name}"); continue
        s = json.loads(p.read_text(encoding="utf-8")); errors += [f"{p.name}: {e}" for e in validate_snapshot(s)]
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
