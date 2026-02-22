from app.parsing import parse_amount_minor


def test_parse_amount_minor_valid_cases() -> None:
    assert parse_amount_minor("10") == 1000
    assert parse_amount_minor("10.5") == 1050
    assert parse_amount_minor("10,50") == 1050
    assert parse_amount_minor("  999,99 ") == 99999


def test_parse_amount_minor_invalid_cases() -> None:
    assert parse_amount_minor("0") is None
    assert parse_amount_minor("-10") is None
    assert parse_amount_minor("10,999") is None
    assert parse_amount_minor("abc") is None
    assert parse_amount_minor("10..2") is None

