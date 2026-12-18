# Import validator

Personal project using sample records.

I am practising checking records before they are loaded. If a row is
bad, I want it saved with the reason, not just dropped.

## What it does

`generate_data.py` makes 500 sample transaction rows (CSV, plus JSON and XML samples) with 6 planted errors.

`validate.py` checks each row for:
- missing required fields
- duplicate transaction_id
- bad dates
- amounts that are not positive numbers
- unknown status codes

Clean rows go to `output/clean.csv`. Bad rows go to `output/rejected.csv` with a `reject_reason`.

Result on my test file: 500 rows, 494 clean, 6 rejected.

## Run it

```
python3 generate_data.py
python3 validate.py
```

Tests in `tests/test_validate.py` cover a good row, a negative amount, and a duplicate id.

Still to do: load the clean rows into SQLite, then SQL checks for large
amounts and repeat transactions. Excel summary after that.

The rules are simple and the records are sample data. It checks records, it
does not detect fraud.
