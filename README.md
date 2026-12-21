# Import validator

A check that runs before transaction records load into a database, so bad rows get caught with a reason. Sample records I generated, in CSV, JSON, and XML. Real payment data is not mine to publish.

Sample set: 500 in, 494 clean, 6 rejected, each with a reason:

| Reason | Count |
|---|---|
| Missing required field | 2 |
| Amount not positive | 1 |
| Bad date | 1 |
| Unknown status code | 1 |
| Duplicate transaction ID | 1 |

## How it works

`validate.py` reads any of the three formats, one row per transaction. It trims spaces and normalises case first, so `" cad "` and `" Online "` pass. Checks: missing fields, duplicate IDs, bad dates, non-positive amounts (infinity and over-two-decimal amounts fail), currency not three letters, unknown status or channel. Tests cover the extra checks; the six rejects above are planted in the sample.

Clean rows go to `output/clean.csv` and SQLite, rejected to `output/rejected.csv` with the reason. Each run writes `summary.json` with the reject rate and a SQLite `runs` row. If raw ≠ clean + rejected, the run stops.

Standard library only. Limit: record shape only, not whether a payment is genuine.

```
python3 generate_data.py
python3 validate.py --format csv
python3 validate.py --format json
python3 validate.py --format xml
python3 -m pytest tests/
```
