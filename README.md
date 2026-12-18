# Import validator

Personal project using sample transaction records.

Checks each record before it is loaded: missing required fields,
duplicate transaction IDs, bad dates, amounts that are not positive
numbers, and unknown status codes. Rows that pass go to
`output/clean.csv`. Rows that fail go to `output/rejected.csv` with a
`reject_reason`, so each problem can be followed up instead of the row
quietly disappearing.

`generate_data.py` writes the sample file as CSV, with JSON and XML
copies of the same records. `validate.py` runs the checks on the CSV.

Run it:

```
python3 generate_data.py
python3 validate.py
python3 -m pytest tests/
```

The tests cover a clean row, a negative amount, and a duplicate ID.
