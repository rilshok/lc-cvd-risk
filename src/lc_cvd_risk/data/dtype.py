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


class CACDRS(StrEnum):
    """Coronary artery calcium category of the CAC-DRS scale."""

    A0 = "A0"
    A1 = "A1"
    A2 = "A2"
    A3 = "A3"

    @classmethod
    def from_agatston(cls, score: float) -> CACDRS:
        """Categorize an Agatston `score`: A0 is 0, A1 below 100, A2 below 300."""
        if score <= 0:
            return cls.A0
        if score < 100:  # ruff: ignore[magic-value-comparison]
            return cls.A1
        if score < 300:  # ruff: ignore[magic-value-comparison]
            return cls.A2
        return cls.A3
