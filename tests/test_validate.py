import csv
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from validate import check, load_csv, load_json, load_xml, run, split_rows

good = {"transaction_id": "T1", "customer_id": "C001",
        "transaction_date": "2026-11-01", "amount": "10",
        "currency": "CAD", "channel": "online", "status_code": "OK"}


def test_good_row_passes():
    assert check(good, set()) == ""


def test_missing_field_rejected():
    assert check({**good, "customer_id": ""}, set()) == "missing required field"
    assert check({**good, "currency": ""}, set()) == "missing required field"
    assert check({**good, "transaction_id": ""}, set()) == "missing required field"


def test_duplicate_rejected():
    assert check(good, {"T1"}) == "duplicate transaction_id"


def test_bad_date_rejected():
    assert check({**good, "transaction_date": "2026-13-40"}, set()) == "bad date"


def test_negative_amount_rejected():
    assert check({**good, "amount": "-5"}, set()) == "amount not positive"


def test_zero_amount_rejected():
    assert check({**good, "amount": "0"}, set()) == "amount not positive"


def test_amount_not_a_number_rejected():
    assert check({**good, "amount": "ten"}, set()) == "amount not a number"


def test_unknown_status_rejected():
    assert check({**good, "status_code": "XYZ"}, set()) == "unknown status_code"


def test_split_reconciles():
    rows = [good, {**good, "transaction_id": "T2", "amount": "-1"}, dict(good)]
    clean, rejected = split_rows(rows)
    assert len(rows) == len(clean) + len(rejected) == 3
    assert len(clean) == 1 and len(rejected) == 2


def write_sample(tmp_path, fmt):
    if fmt == "csv":
        path = tmp_path / "in.csv"
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(good)); w.writeheader(); w.writerow(good)
    elif fmt == "json":
        path = tmp_path / "in.json"
        path.write_text(json.dumps([good]))
    else:
        path = tmp_path / "in.xml"
        cells = "".join(f"<{k}>{v}</{k}>" for k, v in good.items())
        path.write_text(f"<transactions><transaction>{cells}</transaction></transactions>")
    return path


def test_loaders_read_same_record(tmp_path):
    assert load_csv(write_sample(tmp_path, "csv"))[0]["transaction_id"] == "T1"
    assert load_json(write_sample(tmp_path, "json"))[0]["amount"] == "10"
    assert load_xml(write_sample(tmp_path, "xml"))[0]["status_code"] == "OK"


def test_run_writes_outputs_and_sqlite(tmp_path):
    summary = run(write_sample(tmp_path, "csv"), "csv", tmp_path / "out")
    assert summary["raw"] == summary["clean"] + summary["rejected"] == 1
    assert json.loads((tmp_path / "out/summary.json").read_text())["clean"] == 1
    con = sqlite3.connect(tmp_path / "out/imports.db")
    assert con.execute("SELECT count(*) FROM transactions").fetchone()[0] == 1
    assert con.execute("SELECT raw_count, clean_count FROM runs").fetchone() == (1, 1)
    con.close()


def test_whitespace_and_case_are_cleaned():
    messy = {**good, "transaction_id": " T9 ", "currency": " cad ",
             "status_code": " ok "}
    clean, rejected = split_rows([messy])
    assert not rejected
    assert clean[0]["transaction_id"] == "T9"
    assert clean[0]["currency"] == "CAD"
    assert clean[0]["status_code"] == "OK"


def test_json_null_becomes_empty_not_the_word_none(tmp_path):
    path = tmp_path / "in.json"
    path.write_text(json.dumps([{**good, "customer_id": None}]))
    rows = load_json(path)
    assert rows[0]["customer_id"] == ""
    assert split_rows(rows)[1][0]["reject_reason"] == "missing required field"


def test_infinity_amount_and_bad_currency_rejected():
    assert check({**good, "amount": "inf"}, set()) == "amount not a number"
    assert check({**good, "currency": "CA"}, set()) == "bad currency"

def test_unknown_channel_and_cents_rejected():
    assert check({**good, "channel": "fax"}, set()) == "unknown channel"
    assert check({**good, "amount": "10.999"}, set()) == "amount has more than 2 decimal places"


def test_channel_case_and_spaces_pass():
    rows = [{"transaction_id": "T1", "customer_id": "C1",
             "transaction_date": "2026-01-01", "amount": "10.00",
             "currency": " cad ", "channel": " Online ",
             "status_code": " ok "}]
    clean, rejected = split_rows(rows)
    assert len(clean) == 1 and not rejected
