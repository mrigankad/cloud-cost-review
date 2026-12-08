#!/usr/bin/env python3
"""Check a cloud billing export and, optionally, a cost findings table.

Usage:
    python check_cloud_cost.py billing.csv [--findings findings.md] [--tag-key team]

billing.csv needs the columns service, resource_id, usage_type, cost, tags. The tags
column holds key=value pairs separated by semicolons, for example env=prod;team=pay.
The checker prints spend by service, the untagged share and the top resources, then
one OK, WARN or FAIL line per check. With --findings, the markdown file needs a table
with the columns ID, Finding, Service, Monthly saving (USD), Effort, Risk and Evidence,
and a final "Status:" line.

Score: OK counts 1, WARN counts 0.5, FAIL counts 0, over all checks, times 100.
Exit code is always 0.
"""
import argparse
import csv
import re

REQUIRED = ["service", "resource_id", "usage_type", "cost", "tags"]
EGRESS_RE = re.compile(r"datatransfer-out|data-transfer-out|egress|internet-out", re.I)
STORAGE_RE = re.compile(r"storage|\bebs\b|volume|snapshot|bucket|disk", re.I)
TIERED_RE = re.compile(r"\bia\b|-ia-|infrequent|archive|cold|nearline|glacier|onezone", re.I)
COMPUTE_RE = re.compile(r"instance|compute|boxusage|\bvm\b|node-hours", re.I)
ONDEMAND_RE = re.compile(r"on-?demand", re.I)
IDLE_RE = re.compile(r"idle|unattached|unused|orphan", re.I)
STATUS_RE = re.compile(r"^Status:\s*(DONE_WITH_CONCERNS|DONE|BLOCKED)\b", re.M)
FINDING_WORDS = [("ID", "id"), ("Finding", "finding"), ("Service", "service"),
                 ("Monthly saving", "saving"), ("Effort", "effort"), ("Risk", "risk"),
                 ("Evidence", "evidence")]


def money(text):
    cleaned = (text or "").replace(",", "").replace("$", "").replace("USD", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def pct(part, whole):
    return 100.0 * part / whole if whole else 0.0


def read_bill(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        header = [(h or "").strip().lower() for h in (reader.fieldnames or [])]
        rows = []
        for line_no, raw in enumerate(reader, start=2):
            rows.append((line_no, {(k or "").strip().lower(): (v or "").strip()
                                   for k, v in raw.items()}))
    return header, rows


def tag_value(text, key):
    for part in re.split(r"[;|]", text or ""):
        if "=" in part:
            k, v = part.split("=", 1)
            if k.strip().lower() == key:
                return v.strip()
    return ""


def read_findings(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    blocks, current = [], []
    for ln in text.splitlines():
        if ln.strip().startswith("|"):
            current.append(ln.strip())
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)
    for block in blocks:
        header = [c.strip().lower() for c in block[0].strip("|").split("|")]
        if any("saving" in h for h in header):
            rows = []
            for ln in block[1:]:
                if re.match(r"^\|?\s*:?-{3,}", ln):
                    continue
                rows.append([c.strip() for c in ln.strip("|").split("|")])
            return text, header, rows
    return text, None, []


def col_index(header, word):
    for i, h in enumerate(header):
        if (h == "id") if word == "id" else (word in h):
            return i
    return None


def cell(row, idx):
    return row[idx] if idx is not None and idx < len(row) else ""


def check_findings(path, services, resource_ids, total):
    if path is None:
        return [("WARN", "findings: no --findings file given, findings not validated")]
    try:
        text, header, rows = read_findings(path)
    except OSError as exc:
        return [("FAIL", f"findings: cannot read {path}: {exc}")]
    if header is None:
        return [("FAIL", "findings: no table with a Monthly saving column")]
    res = [("OK", f"findings: table found with {len(rows)} rows")]
    idx = {word: col_index(header, word) for _, word in FINDING_WORDS}
    missing = [name for name, word in FINDING_WORDS if idx[word] is None]
    if missing:
        res.append(("FAIL", "findings: table missing columns " + ", ".join(missing)))
    else:
        res.append(("OK", "findings: all seven columns present"))
    if not rows or missing:
        return res + [_status(text)]

    bad_id = [cell(r, idx["id"]) or "(blank)" for r in rows
              if not re.fullmatch(r"F\d+", cell(r, idx["id"]))]
    res.append(("FAIL", f"finding IDs must be F1, F2, ...: {', '.join(bad_id)}") if bad_id
               else ("OK", "finding IDs: all match F<number>"))

    savings = [money(cell(r, idx["saving"])) for r in rows]
    bad_saving = [cell(r, idx["id"]) for r, s in zip(rows, savings) if s is None or s < 0]
    res.append(("FAIL", f"monthly saving not a number of USD >= 0: {', '.join(bad_saving)}")
               if bad_saving else ("OK", "monthly saving: every row is a number of USD"))

    bad_effort = [cell(r, idx["id"]) for r in rows
                  if cell(r, idx["effort"]).upper() not in ("S", "M", "L")]
    res.append(("FAIL", f"effort must be S, M or L: {', '.join(bad_effort)}") if bad_effort
               else ("OK", "effort: every row is S, M or L"))

    bad_risk = [cell(r, idx["id"]) for r in rows
                if cell(r, idx["risk"]).lower() not in ("low", "medium", "high")]
    res.append(("FAIL", f"risk must be Low, Medium or High: {', '.join(bad_risk)}") if bad_risk
               else ("OK", "risk: every row is Low, Medium or High"))

    no_proof = [cell(r, idx["id"]) for r in rows
                if "`" not in cell(r, idx["evidence"])
                and not any(rid and rid in cell(r, idx["evidence"]) for rid in resource_ids)]
    res.append(("FAIL", f"evidence without a command or a bill resource ID: {', '.join(no_proof)}")
               if no_proof else ("OK", "evidence: every row cites a command or a resource ID"))

    unknown = [cell(r, idx["id"]) for r in rows if cell(r, idx["service"]).lower() not in services]
    res.append(("WARN", f"service not found in the bill: {', '.join(unknown)}") if unknown
               else ("OK", "services: every finding names a service in the bill"))

    saved = sum(s for s in savings if s)
    if saved > total:
        res.append(("FAIL", f"savings ${saved:,.2f} exceed total spend ${total:,.2f}"))
    elif total and saved > 0.6 * total:
        res.append(("WARN", f"savings ${saved:,.2f} are {pct(saved, total):.0f}% of spend, recheck the estimates"))
    else:
        res.append(("OK", f"savings ${saved:,.2f} per month, {pct(saved, total):.1f}% of spend"))
    return res + [_status(text)]


def _status(text):
    if STATUS_RE.search(text):
        return ("OK", "status line present")
    return ("FAIL", "status line missing: Status: DONE, DONE_WITH_CONCERNS or BLOCKED")


def main():
    ap = argparse.ArgumentParser(description="Check a cloud billing CSV and a cost findings table.")
    ap.add_argument("bill", help="billing CSV with service, resource_id, usage_type, cost, tags")
    ap.add_argument("--findings", help="markdown file with the findings table")
    ap.add_argument("--tag-key", default="team", help="tag key that names an owner (default: team)")
    args = ap.parse_args()

    print(f"Cloud cost review check: {args.bill}")
    try:
        header, rows = read_bill(args.bill)
    except OSError as exc:
        print(f"[FAIL] cannot read {args.bill}: {exc}")
        print("Score: 0/100")
        return 0
    missing = [c for c in REQUIRED if c not in header]
    if missing:
        print(f"[FAIL] billing columns missing: {', '.join(missing)}")
        print("Score: 0/100")
        return 0

    valid, bad_cost, negative = [], [], []
    for line_no, row in rows:
        amount = money(row["cost"])
        if amount is None:
            bad_cost.append(str(line_no))
            continue
        if amount < 0:
            negative.append(str(line_no))
        valid.append((line_no, row, amount))
    total = sum(a for _, _, a in valid)
    if not valid or total <= 0:
        print("[FAIL] no spend rows with a positive total")
        print("Score: 0/100")
        return 0

    by_service, per_resource = {}, {}
    for _, row, amount in valid:
        svc = row["service"] or "(blank)"
        rid = row["resource_id"] or "(no id)"
        by_service[svc] = by_service.get(svc, 0.0) + amount
        per_resource[rid] = per_resource.get(rid, 0.0) + amount
    print(f"Total spend: ${total:,.2f} over {len(valid)} rows")
    print("Spend by service:")
    for svc, amount in sorted(by_service.items(), key=lambda kv: -kv[1])[:8]:
        print(f"  {svc:<24} ${amount:>12,.2f} {pct(amount, total):>6.1f}%")

    untagged = sum(a for _, r, a in valid if not tag_value(r["tags"], args.tag_key))
    print(f"Untagged share: {pct(untagged, total):.1f}% (${untagged:,.2f}) with no '{args.tag_key}' tag")
    print("Top resources:")
    for rid, amount in sorted(per_resource.items(), key=lambda kv: -kv[1])[:5]:
        print(f"  {rid:<28} ${amount:>12,.2f} {pct(amount, total):>6.1f}%")

    egress = sum(a for _, r, a in valid if EGRESS_RE.search(r["usage_type"]))
    storage = [(r, a) for _, r, a in valid if STORAGE_RE.search(r["usage_type"])]
    storage_sum = sum(a for _, a in storage)
    tiered = any(TIERED_RE.search(r["usage_type"]) for r, _ in storage)
    compute = [(r, a) for _, r, a in valid if COMPUTE_RE.search(r["usage_type"])]
    compute_sum = sum(a for _, a in compute)
    ondemand = sum(a for r, a in compute if ONDEMAND_RE.search(r["usage_type"]))
    idle = sum(a for _, r, a in valid if IDLE_RE.search(r["usage_type"]))

    res = [("OK", f"billing columns: all {len(REQUIRED)} present")]
    res.append(("FAIL", f"cost not numeric on lines {', '.join(bad_cost)}") if bad_cost
               else ("OK", f"cost values: all {len(valid)} rows numeric"))
    res.append(("WARN", f"negative cost rows (credits or refunds) on lines {', '.join(map(str, negative))}")
               if negative else ("OK", "negative cost rows: none"))
    up = pct(untagged, total)
    if up <= 5:
        res.append(("OK", f"untagged spend {up:.1f}% (limit 5 percent)"))
    elif up <= 15:
        res.append(("WARN", f"untagged spend {up:.1f}% is above 5 percent, tag the top owners first"))
    else:
        res.append(("FAIL", f"untagged spend {up:.1f}% is above 15 percent, owners unknown"))
    ep = pct(egress, total)
    res.append(("WARN", f"data egress {ep:.1f}% of spend (above 10 percent), review destinations")
               if ep > 10 else ("OK", f"data egress {ep:.1f}% of spend"))
    sp = pct(storage_sum, total)
    if sp > 15 and not tiered:
        res.append(("WARN", f"storage {sp:.1f}% of spend with no infrequent or archive tier in usage types"))
    else:
        res.append(("OK", f"storage {sp:.1f}% of spend, tiers {'seen' if tiered else 'not needed'}"))
    if not compute_sum:
        res.append(("OK", "commitments: no compute rows to compare"))
    else:
        op = pct(ondemand, compute_sum)
        res.append(("WARN", f"on-demand is {op:.1f}% of compute spend (above 50 percent), test a savings plan")
                   if op > 50 else ("OK", f"on-demand is {op:.1f}% of compute spend"))
    res.append(("WARN", f"idle lines ${idle:,.2f} ({pct(idle, total):.1f}% of spend), see idle findings")
               if idle > 0 else ("OK", "idle lines: none in usage types"))

    services = {s.lower() for s in by_service}
    resource_ids = {r["resource_id"] for _, r, _ in valid if r["resource_id"]}
    res += check_findings(args.findings, services, resource_ids, total)

    print("Checks:")
    for status, msg in res:
        print(f"[{status:<4}] {msg}")
    ok = sum(1 for s, _ in res if s == "OK")
    warn = sum(1 for s, _ in res if s == "WARN")
    fail = sum(1 for s, _ in res if s == "FAIL")
    score = round(100 * (ok + 0.5 * warn) / len(res))
    print(f"OK {ok}  WARN {warn}  FAIL {fail}  of {len(res)} checks")
    print(f"Score: {score}/100")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
