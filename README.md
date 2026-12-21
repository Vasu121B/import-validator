# Import validator

Personal project using sample transaction records. I wanted to practise
what happens before records are loaded into a database.

`validate.py` reads the same records from CSV, JSON, or XML and checks
each one: missing required fields, duplicate transaction IDs, bad
dates, amounts that are not positive numbers, and unknown status
codes. Rows that pass go to `output/clean.csv` and into a SQLite
database. Rows that fail go to `output/rejected.csv` with the reason,
so nothing just disappears. Each run writes `output/summary.json`
with the counts, and raw must equal clean plus rejected.

It uses only the Python standard library. One limit: it checks
record shape, not whether a payment itself is genuine.

Run it:

```
python3 generate_data.py
python3 validate.py --format csv
python3 validate.py --format json
python3 validate.py --format xml
python3 -m pytest tests/
```
