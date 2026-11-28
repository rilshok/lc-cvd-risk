"""Value types of the data models."""

from __future__ import annotations

from enum import StrEnum


class Gender(StrEnum):
    """Gender of a patient."""

    MALE = "male"
    FEMALE = "female"


class Presence(StrEnum):
    """Whether a finding is present."""

    YES = "yes"
    NO = "no"
