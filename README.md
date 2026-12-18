# Import validator

Personal project, synthetic data only. No real customer data.

I made this to practise the back-office check that happens before records load into a system: bad rows should not go in silently, and every rejected row needs a reason.

## What it does

`generate_data.py` makes 500 fake transaction rows (CSV, plus JSON and XML samples) with 6 planted errors.

`validate.py` checks each row for:
- missing required fields
- duplicate transaction_id
- bad dates
- amounts that are not positive numbers
- unknown status codes

Clean rows go to `output/clean.csv`. Bad rows go to `output/rejected.csv` with a `reject_reason`.

Result: raw 500, clean 494, rejected 6. The counts have to add up: raw = clean + rejected. The script asserts that.

## Run it

```
python3 generate_data.py
python3 validate.py
```

Tests in `tests/test_validate.py` cover a good row, a negative amount, and a duplicate id.

## Next

- Load clean rows into SQLite and reconcile the counts in SQL
- Alert rules in SQL (large amount, rapid repeat) with a review queue
- Excel summary by reject reason

## Limits

Synthetic data, simple rules. This is record checking, not fraud detection.
