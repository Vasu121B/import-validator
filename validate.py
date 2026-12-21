"""Check sample transaction records before loading them.

Rows that pass go to clean.csv and SQLite. Rows that fail go to
rejected.csv with a reason. Every run also writes summary.json, and
the counts must add up: raw = clean + rejected.
"""
import argparse
import csv
import json
import sqlite3
import xml.etree.ElementTree as ET
from collections import Counter
from math import isfinite
from datetime import date, datetime, timezone
from pathlib import Path

base = Path(__file__).parent
KNOWN_STATUS = {"OK", "PENDING"}
KNOWN_CHANNEL = {"online", "branch", "mobile"}
FIELDS = ["transaction_id", "customer_id", "transaction_date",
          "amount", "currency", "channel", "status_code"]


def load_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_json(path):
    with open(path) as f:
        return [{k: ("" if v is None else str(v)) for k, v in row.items()}
                for row in json.load(f)]


def load_xml(path):
    root = ET.parse(path).getroot()
    return [{field: (item.findtext(field) or "") for field in FIELDS}
            for item in root.findall("transaction")]


LOADERS = {"csv": load_csv, "json": load_json, "xml": load_xml}


def check(row, seen_ids):
    """Return a rejection reason, or '' if the row is clean."""
    if not row.get("transaction_id") or not row.get("customer_id") or not row.get("currency"):
        return "missing required field"
    if row["transaction_id"] in seen_ids:
        return "duplicate transaction_id"
    try:
        date.fromisoformat(row["transaction_date"])
    except (ValueError, TypeError):
        return "bad date"
    try:
        amount = float(row["amount"])
        if not isfinite(amount):
            return "amount not a number"
        if amount <= 0:
            return "amount not positive"
    except (ValueError, TypeError):
        return "amount not a number"
    if len(row["currency"]) != 3 or not row["currency"].isalpha():
        return "bad currency"
    if round(amount, 2) != amount:
        return "amount has more than 2 decimal places"
    if row.get("status_code") not in KNOWN_STATUS:
        return "unknown status_code"
    if row.get("channel") not in KNOWN_CHANNEL:
        return "unknown channel"
    return ""


def split_rows(rows):
    clean, rejected, seen = [], [], set()
    for row in rows:
        row = {field: str(row.get(field) or "").strip() for field in FIELDS}
        row["currency"] = row["currency"].upper()
        row["status_code"] = row["status_code"].upper()
        row["channel"] = row["channel"].lower()
        reason = check(row, seen)
        if row["transaction_id"]:
            seen.add(row["transaction_id"])
        if reason:
            rejected.append({**row, "reject_reason": reason})
        else:
            clean.append(row)
    return clean, rejected


def write_csv(path, rows, fields):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def load_sqlite(db_path, clean, summary):
    con = sqlite3.connect(db_path)
    try:
        con.execute("DROP TABLE IF EXISTS transactions")
        con.execute(
            "CREATE TABLE transactions (transaction_id TEXT PRIMARY KEY, "
            "customer_id TEXT, transaction_date TEXT, amount REAL, "
            "currency TEXT, channel TEXT, status_code TEXT)")
        con.executemany(
            "INSERT INTO transactions VALUES (?,?,?,?,?,?,?)",
            [(r["transaction_id"], r["customer_id"], r["transaction_date"],
              float(r["amount"]), r["currency"], r["channel"], r["status_code"])
             for r in clean])
        con.execute(
            "CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, "
            "run_at TEXT, input_format TEXT, raw_count INTEGER, "
            "clean_count INTEGER, rejected_count INTEGER)")
        con.execute(
            "INSERT INTO runs (run_at, input_format, raw_count, clean_count, rejected_count) "
            "VALUES (?,?,?,?,?)",
            (summary["run_at"], summary["input_format"], summary["raw"],
             summary["clean"], summary["rejected"]))
        con.commit()
    finally:
        con.close()


def run(input_path, input_format, out_dir):
    rows = LOADERS[input_format](input_path)
    clean, rejected = split_rows(rows)
    if len(rows) != len(clean) + len(rejected):
        raise ValueError("counts do not reconcile")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(out_dir / "clean.csv", clean, FIELDS)
    write_csv(out_dir / "rejected.csv", rejected, FIELDS + ["reject_reason"])
    summary = {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "input_format": input_format,
        "raw": len(rows),
        "clean": len(clean),
        "rejected": len(rejected),
        "reject_reasons": dict(Counter(r["reject_reason"] for r in rejected)),
        "reject_rate_percent": round(len(rejected) / len(rows) * 100, 1) if rows else 0,
    }
    with open(out_dir / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    load_sqlite(out_dir / "imports.db", clean, summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description="Validate sample transaction records.")
    parser.add_argument("--format", choices=LOADERS, default="csv")
    parser.add_argument("--input", help="input file (default: data/transactions_raw.<format>)")
    parser.add_argument("--output-dir", default=str(base / "output"))
    args = parser.parse_args()
    input_path = args.input or base / "data" / f"transactions_raw.{args.format}"
    summary = run(input_path, args.format, args.output_dir)
    print(f"raw={summary['raw']} clean={summary['clean']} rejected={summary['rejected']}")


if __name__ == "__main__":
    main()
