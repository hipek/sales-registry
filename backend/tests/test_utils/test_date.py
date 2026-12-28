from datetime import date

from app.utils.date import get_current_quarter, get_quarter_date_range


def test_get_quarter_date_range_all_quarters():
    assert get_quarter_date_range(2026, 1) == (date(2026, 1, 1), date(2026, 3, 31))
    assert get_quarter_date_range(2026, 2) == (date(2026, 4, 1), date(2026, 6, 30))
    assert get_quarter_date_range(2026, 3) == (date(2026, 7, 1), date(2026, 9, 30))
    assert get_quarter_date_range(2026, 4) == (date(2026, 10, 1), date(2026, 12, 31))


def test_get_quarter_date_range_leap_year():
    # Quarter end months are always Mar/Jun/Sep/Dec, so leap years do not shift ranges.
    assert get_quarter_date_range(2024, 1) == (date(2024, 1, 1), date(2024, 3, 31))


def test_get_current_quarter_returns_valid():
    year, quarter = get_current_quarter()
    assert year >= 2024
    assert 1 <= quarter <= 4
