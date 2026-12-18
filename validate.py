"""Piece 1 starter validator: split raw rows into clean and rejected.
Rule: every raw row ends up in exactly one file, so raw = clean + rejected.
"""
import csv
from datetime import date
from pathlib import Path

base = Path(__file__).parent
KNOWN_STATUS = {"OK", "PENDING"}

def check(row, seen_ids):
    """Return a rejection reason, or '' if the row is clean."""
    if not row["transaction_id"] or not row["customer_id"] or not row["currency"]:
        return "missing required field"
    if row["transaction_id"] in seen_ids:
        return "duplicate transaction_id"
    try:
        date.fromisoformat(row["transaction_date"])
    except ValueError:
        return "bad date"
    try:
        if float(row["amount"]) <= 0:
            return "amount not positive"
    except ValueError:
        return "amount not a number"
    if row["status_code"] not in KNOWN_STATUS:
        return "unknown status_code"
    return ""

def main():
    with open(base / "data/transactions_raw.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    clean, rejected, seen = [], [], set()
    for row in rows:
        reason = check(row, seen)
        seen.add(row["transaction_id"])
        (rejected if reason else clean).append({**row, "reject_reason": reason} if reason else row)
    out = base / "output"; out.mkdir(exist_ok=True)
    with open(out / "clean.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(clean)
    with open(out / "rejected.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + ["reject_reason"]); w.writeheader(); w.writerows(rejected)
    print(f"raw={len(rows)} clean={len(clean)} rejected={len(rejected)}")
    assert len(rows) == len(clean) + len(rejected), "counts do not reconcile"

if __name__ == "__main__":
    main()
