from datetime import date

import pytest

from medisort.gs1 import GS, check_gtin, parse_date, parse_element_string

TODAY = date(2026, 12, 29)


def test_fixed_then_variable_fields():
    fields = parse_element_string("010950600013435217270131" + "10ABC123")
    assert fields == {"01": "09506000134352", "17": "270131", "10": "ABC123"}


def test_variable_field_ends_at_gs():
    fields = parse_element_string("0109506000134352" + "10AB-C1" + GS + "17270100" + "21SN9")
    assert fields == {"01": "09506000134352", "10": "AB-C1", "17": "270100", "21": "SN9"}


def test_unknown_ai_raises():
    with pytest.raises(ValueError, match="unknown AI"):
        parse_element_string("99ABC")


def test_bad_gtin_check_digit_raises():
    with pytest.raises(ValueError, match="check digit"):
        check_gtin("09506000134353")


def test_truncated_fixed_field_raises():
    with pytest.raises(ValueError, match="data ends first"):
        parse_element_string("17270")


def test_repeated_ai_raises():
    with pytest.raises(ValueError, match="twice"):
        parse_element_string("10A" + GS + "10B")


def test_day_00_is_last_day_of_month():
    assert parse_date("270200", TODAY) == date(2027, 2, 28)
    assert parse_date("280200", TODAY) == date(2028, 2, 29)


def test_century_window():
    assert parse_date("760101", TODAY) == date(2076, 1, 1)
    assert parse_date("770101", TODAY) == date(1977, 1, 1)
