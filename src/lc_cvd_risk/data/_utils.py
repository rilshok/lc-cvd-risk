"""Private helpers for the data models."""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from dateutil.parser import parse


def to_iso_date(value: object) -> str:
    """Convert `value` to an ISO `YYYY-MM-DD` date string."""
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


def to_identifier(value: object) -> str:
    """Strip surrounding whitespace from the identifier `value`."""
    if not isinstance(value, str):
        msg = f"identifier must be a string, got {type(value).__name__}"
        # Pydantic reports only `ValueError` as a validation error.
        raise ValueError(msg)  # ruff: ignore[type-check-without-type-error]
    identifier = value.strip()
    if identifier:
        return identifier
    msg = "identifier must not be blank"
    raise ValueError(msg)


type Gender = Literal["male", "female"]

_GENDER_ALIASES: dict[str, Gender] = {
    "male": "male",
    "female": "female",
    "m": "male",
    "f": "female",
    "м": "male",
    "ж": "female",
    "муж": "male",
    "жен": "female",
    "мужской": "male",
    "женский": "female",
}


def to_gender(value: object) -> Gender:
    """Normalize a gender string or abbreviation to `male` or `female`."""
    if not isinstance(value, str):
        msg = f"gender must be a string, got {type(value).__name__}"
        # Pydantic reports only `ValueError` as a validation error.
        raise ValueError(msg)  # ruff: ignore[type-check-without-type-error]
    gender = value.strip().lower()
    if gender not in _GENDER_ALIASES:
        msg = f"unknown gender: {value!r}"
        raise ValueError(msg)
    return _GENDER_ALIASES[gender]
