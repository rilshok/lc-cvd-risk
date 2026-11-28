"""Private helpers for the data models."""

from __future__ import annotations

from datetime import date, datetime

from dateutil.parser import parse


def to_iso_date(value: object) -> str:
    """Convert `value` to an ISO `YYYY-MM-DD` date string.

    Args:
        value: A `date`, a `datetime` or a date string.

    Returns:
        The date in ISO format.

    Raises:
        ValueError: If `value` is not a date or a parsable date string.
    """
    match value:
        case datetime():
            return value.date().isoformat()
        case date():
            return value.isoformat()
        case str():
            return parse(value).date().isoformat()
        case _:
            message = f"unsupported date: {value!r}"
            raise ValueError(message)
