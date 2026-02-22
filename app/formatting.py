from __future__ import annotations

from app.constants import MONTH_NAMES_RU


def format_amount(amount_minor: int) -> str:
    value = amount_minor / 100
    text = f"{value:.2f}"
    if text.endswith(".00"):
        text = text[:-3]
    elif text.endswith("0"):
        text = text[:-1]
    return text.replace(".", ",")


def format_categories(categories: list[dict]) -> str:
    if not categories:
        return "Категории пока не добавлены."
    lines = ["Категории:"]
    for category in categories:
        if category["is_default"]:
            lines.append(f"• {category['name']} (по умолчанию)")
        else:
            lines.append(f"• {category['name']}")
    return "\n".join(lines)


def format_monthly_report(title: str, total: int, rows: list[dict]) -> str:
    lines = [title, f"Всего: {format_amount(total)}", ""]
    if not rows:
        lines.append("Трат за этот период пока нет.")
        return "\n".join(lines)
    lines.append("По категориям:")
    for row in rows:
        lines.append(f"• {row['category_name']}: {format_amount(row['total_minor'])}")
    return "\n".join(lines)


def format_category_year_report(
    year: int,
    category_name: str,
    total: int,
    monthly: list[int],
    through_month: int,
) -> str:
    visible_months = max(1, min(through_month, len(monthly)))
    lines = [
        f"Год: {year}",
        f"Категория: {category_name}",
        f"Всего: {format_amount(total)}",
        "",
        "По месяцам:",
    ]
    for index in range(1, visible_months + 1):
        amount = monthly[index - 1]
        lines.append(f"{MONTH_NAMES_RU[index - 1]}: {format_amount(amount)}")
    return "\n".join(lines)
