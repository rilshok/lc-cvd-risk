"""Value types of the data models."""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

type Gender = Literal["male", "female"]


class Presence(StrEnum):
    """Whether a finding is present."""

    YES = "yes"
    NO = "no"
