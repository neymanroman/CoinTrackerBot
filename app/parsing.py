from __future__ import annotations

from decimal import Decimal, InvalidOperation
import re


AMOUNT_PATTERN = re.compile(r"^\d{1,12}(?:[.,]\d{1,2})?$")


def parse_amount_minor(text: str) -> int | None:
    raw = text.strip().replace(" ", "")
    if not raw or not AMOUNT_PATTERN.fullmatch(raw):
        return None

    normalized = raw.replace(",", ".")
    try:
        value = Decimal(normalized)
    except InvalidOperation:
        return None

    if value <= 0:
        return None

    minor = int(value * 100)
    if minor <= 0:
        return None
    return minor
