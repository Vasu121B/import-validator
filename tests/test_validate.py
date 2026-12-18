import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent.parent))
from validate import check
good = {"transaction_id":"T1","customer_id":"C001","transaction_date":"2026-11-01","amount":"10","currency":"CAD","channel":"online","status_code":"OK"}
def test_good_row_passes(): assert check(good, set()) == ""
def test_negative_amount_rejected(): assert check({**good, "amount":"-5"}, set()) == "amount not positive"
def test_duplicate_rejected(): assert check(good, {"T1"}) == "duplicate transaction_id"
