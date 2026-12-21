# Import validator

A small check that runs before transaction records load into a database, so bad rows get caught with a reason instead of slipping in quietly. It uses sample records I generated, in CSV, JSON, and XML, because real payment data is not mine to publish.

On the sample set: 500 records in, 494 clean, 6 rejected. The six rejects each carry a reason the sender could act on:

| Reason | Count |
|---|---|
| Missing required field | 2 |
| Amount not positive | 1 |
| Bad date | 1 |
| Unknown status code | 1 |
| Duplicate transaction ID | 1 |

## How it works

`validate.py` reads the same records from any of the three formats. One row is one transaction. It trims spaces and upper-cases currency and status codes first, so `" cad "` still passes, then checks for missing fields, duplicate IDs, bad dates, amounts that are not positive numbers (infinity fails, and so do amounts with more than two decimal places), currency codes that are not three letters, and unknown status codes or channels.

Clean rows go to `output/clean.csv` and into SQLite. Rejected rows go to `output/rejected.csv` with the reason, so nothing just disappears. Each run writes `output/summary.json` with the reject rate and adds a row to the SQLite `runs` table. If raw does not equal clean plus rejected, the run stops instead of reporting numbers I cannot trust.

Standard library only, no installs. One honest limit: this checks the shape of a record, not whether a payment itself is genuine.

```
python3 generate_data.py
python3 validate.py --format csv
python3 validate.py --format json
python3 validate.py --format xml
python3 -m pytest tests/
```
