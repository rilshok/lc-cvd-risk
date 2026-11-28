"""Patient model."""

from __future__ import annotations

from hashlib import sha256
from typing import Annotated

from mimesis import Person as _MimesisPerson
from mimesis.enums import Gender as _MimesisGender
from pydantic import AfterValidator, BaseModel, BeforeValidator

from lc_cvd_risk.data._utils import (
    Gender,
    to_gender,
    to_identifier,
    to_iso_date,
)


class Patient(BaseModel):
    """Patient record."""

    identifier: Annotated[str, AfterValidator(to_identifier)]
    gender: Annotated[Gender, BeforeValidator(to_gender)]
    birth_date: Annotated[str, BeforeValidator(to_iso_date)]

    @property
    def full_name(self) -> str:
        """Full name of the patient."""
        digest = sha256(self.identifier.encode("utf-8")).digest()
        seed = int.from_bytes(digest[:8], byteorder="big")
        return _MimesisPerson(seed=seed).full_name(gender=_MimesisGender(self.gender))
