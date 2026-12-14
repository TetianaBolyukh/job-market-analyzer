import pytest

from scraper.scraper.pipelines import normalize_salary


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("25 000 - 34 000 PLN/month", (25000, 34000, 29500)),
        ("15 000 - 18 000 PLN/month", (15000, 18000, 16500)),
    ],
)
def test_monthly_salary_is_unchanged(raw, expected):
    assert normalize_salary(raw) == expected


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("133 - 196 PLN/h", (21280, 31360, 26320)),
        ("95 - 115 PLN/h", (15200, 18400, 16800)),
    ],
)
def test_hourly_rate_is_converted_to_monthly(raw, expected):
    assert normalize_salary(raw) == expected


def test_daily_rate_is_converted_to_monthly():
    assert normalize_salary("800 - 1 000 PLN/day") == (16000, 20000, 18000)


def test_yearly_salary_is_converted_to_monthly():
    assert normalize_salary("120 000 - 180 000 PLN/year") == (10000, 15000, 12500)


def test_single_value_is_used_as_range():
    assert normalize_salary("20 000 PLN/month") == (20000, 20000, 20000)


@pytest.mark.parametrize("raw", [None, "", "No salary info", "Undisclosed Salary"])
def test_missing_salary_returns_none(raw):
    assert normalize_salary(raw) == (None, None, None)