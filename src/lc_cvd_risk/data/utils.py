"""Private helpers for the data models."""

from __future__ import annotations

from datetime import date, datetime
from numbers import Real

from dateutil.parser import parse

from lc_cvd_risk.data.dtype import Gender, Presence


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


_GENDER_ALIASES: dict[str, Gender] = {
    "male": Gender.MALE,
    "female": Gender.FEMALE,
    "m": Gender.MALE,
    "f": Gender.FEMALE,
    "м": Gender.MALE,
    "ж": Gender.FEMALE,
    "муж": Gender.MALE,
    "жен": Gender.FEMALE,
    "мужской": Gender.MALE,
    "женский": Gender.FEMALE,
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


_PRESENCE_ALIASES: dict[str, Presence] = {
    "yes": Presence.YES,
    "no": Presence.NO,
    "1": Presence.YES,
    "0": Presence.NO,
    "true": Presence.YES,
    "false": Presence.NO,
    "t": Presence.YES,
    "f": Presence.NO,
    "да": Presence.YES,
    "нет": Presence.NO,
    "есть": Presence.YES,
}


def to_presence(value: object) -> Presence:
    """Normalize a `0`/`1` code or a yes/no string to `yes` or `no`."""
    if isinstance(value, Real):
        number = float(value)
        value = str(int(number)) if number.is_integer() else str(number)
    if not isinstance(value, str):
        msg = f"presence must be a string or number, got {type(value).__name__}"
        # Pydantic reports only `ValueError` as a validation error.
        raise ValueError(msg)  # ruff: ignore[type-check-without-type-error]
    presence = value.strip().lower()
    if presence not in _PRESENCE_ALIASES:
        msg = f"unknown presence: {value!r}"
        raise ValueError(msg)
    return _PRESENCE_ALIASES[presence]
