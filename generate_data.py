"""Make messy synthetic transaction data. No real customer data."""
import csv, json, random
from pathlib import Path
random.seed(42)
base = Path(__file__).parent / "data"
base.mkdir(exist_ok=True)
rows = []
for i in range(1, 501):
    rows.append({
        "transaction_id": f"T{i:04d}",
        "customer_id": f"C{random.randint(1,80):03d}",
        "transaction_date": f"2026-11-{random.randint(1,28):02d}",
        "amount": round(random.uniform(5, 900), 2),
        "currency": "CAD",
        "channel": random.choice(["online", "branch", "mobile"]),
        "status_code": random.choice(["OK", "OK", "OK", "PENDING"]),
    })
# Planted errors, so the validator has known cases to catch.
rows[10]["customer_id"] = ""                 # missing customer
rows[20]["amount"] = -50                     # negative amount
rows[30]["transaction_date"] = "2026-13-40"  # bad date
rows[40]["status_code"] = "XYZ"              # unknown code
rows[50]["transaction_id"] = rows[49]["transaction_id"]  # duplicate id
rows[60]["currency"] = ""                    # missing currency

fields = list(rows[0].keys())
with open(base / "transactions_raw.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
with open(base / "transactions_raw.json", "w") as f:
    json.dump(rows[:50], f, indent=2)
with open(base / "transactions_raw.xml", "w") as f:
    f.write("<transactions>\n")
    for r in rows[:20]:
        f.write("  <transaction>" + "".join(f"<{k}>{v}</{k}>" for k, v in r.items()) + "</transaction>\n")
    f.write("</transactions>\n")
print(f"Wrote {len(rows)} synthetic rows (6 planted errors)")
