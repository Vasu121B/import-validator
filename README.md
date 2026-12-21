# Import validator

Personal project using sample transaction records. What should be
checked before records load into a database, so bad rows do not get
in quietly?

On the sample records: 500 in, 494 clean, 6 rejected (1.2%), each
with a reason the sender can act on.

`validate.py` reads the same records from CSV, JSON, or XML. One row
is one transaction. Spaces are trimmed and currency/status codes
upper-cased first, so " cad " still passes. Then it checks missing
required fields, duplicate transaction IDs, bad dates, amounts that
are not positive numbers (infinity does not pass, and neither do
amounts with more than 2 decimal places), currency codes that are
not three letters, unknown status codes, and unknown channels.

Clean rows go to `output/clean.csv` and into SQLite. Rejected rows
go to `output/rejected.csv` with the reason, so nothing just
disappears. Each run writes `output/summary.json` with the reject
rate and reasons, plus a row in the SQLite `runs` table. The counts
must add up: raw = clean + rejected, or the run stops.

Standard library only. Limit: it checks record shape, not whether a
payment itself is genuine.

```
python3 generate_data.py
python3 validate.py --format csv
python3 validate.py --format json
python3 validate.py --format xml
python3 -m pytest tests/
```
