"""Person class and related enums."""

from __future__ import annotations

from datetime import date
from enum import StrEnum

from pydantic import BaseModel


class PersonSex(StrEnum):
    """Enum for the sex of a person."""

    MALE = "male"
    FEMALE = "female"


class Person(BaseModel):
    """Class representing a person."""

    sex: PersonSex
    birth_date: date
