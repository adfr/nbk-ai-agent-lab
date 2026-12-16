"""Tests for the three tools you build. Run them with:  pytest -q"""
from agent.tools import validate_iban, lookup_transfer

GOOD = "KW81CBKU0000000000001234560101"  # a valid example IBAN


def test_valid_iban():
    r = validate_iban(GOOD)
    assert r["valid"] is True


def test_spaces_and_lower_case_are_normalised():
    spaced = " ".join(GOOD[i:i + 4] for i in range(0, 30, 4)).lower()
    r = validate_iban(spaced)
    assert r["valid"] is True
    assert r["normalised"] == GOOD


def test_too_short_is_invalid():
    r = validate_iban(GOOD[:29])
    assert r["valid"] is False
    assert "29" in r["reason"] or "length" in r["reason"].lower()


def test_bad_check_digits_are_invalid():
    typo = GOOD[:-1] + ("2" if GOOD[-1] != "2" else "3")
    assert validate_iban(typo)["valid"] is False


def test_not_kuwaiti_is_invalid():
    assert validate_iban("GB82WEST12345698765432")["valid"] is False


def test_lookup_rejected_for_customer():
    rows = lookup_transfer(customer_id="CUST-4417", status="Rejected")
    assert len(rows) == 9
    assert all(r["status"] == "Rejected" for r in rows)


def test_lookup_one_transfer():
    rows = lookup_transfer(transfer_id="TRF-2611-01617")
    assert len(rows) == 1
    assert rows[0]["beneficiary_name"] == "Shuwaikh Auto Parts Co."
