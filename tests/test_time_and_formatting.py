from app.formatting import format_category_year_report
from app.time_utils import current_year_month, months_current_year_to_date


def test_months_current_year_to_date() -> None:
    year, month = current_year_month("Europe/Moscow")
    months = months_current_year_to_date("Europe/Moscow")

    assert len(months) == month
    assert months[0][0] == f"{year:04d}-01"
    assert months[-1][0] == f"{year:04d}-{month:02d}"


def test_format_category_year_report_hides_future_months() -> None:
    monthly = [100] * 12
    text = format_category_year_report(
        year=2026,
        category_name="Еда",
        total=sum(monthly),
        monthly=monthly,
        through_month=2,
    )

    assert "Январь:" in text
    assert "Февраль:" in text
    assert "Март:" not in text

