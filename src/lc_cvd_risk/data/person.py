"""Person and patient models."""

from __future__ import annotations

from hashlib import sha256
from typing import Annotated

from mimesis import Person as _MimesisPerson
from mimesis.enums import Gender as _MimesisGender
from pydantic import BaseModel, BeforeValidator

from lc_cvd_risk.data._utils import to_gender, to_identifier, to_iso_date
from lc_cvd_risk.data.dtype import Gender, Residence


class Patient(BaseModel):
    """Patient record."""

    identifier: Annotated[str, BeforeValidator(to_identifier)]
    gender: Annotated[Gender, BeforeValidator(to_gender)]

    @property
    def full_name(self) -> str:
        """Full name of the patient."""
        digest = sha256(self.identifier.encode("utf-8")).digest()
        seed = int.from_bytes(digest[:8], byteorder="big")
        return _MimesisPerson(seed=seed).full_name(gender=_MimesisGender(self.gender))


class Person(BaseModel):
    """Personal data of a person."""

    insurance_number: Annotated[str, BeforeValidator(to_identifier)]
    first_name: str
    middle_name: str
    last_name: str
    gender: Annotated[Gender, BeforeValidator(to_gender)]
    birth_date: Annotated[str, BeforeValidator(to_iso_date)]
    district: str
    locality: str
    residence: Residence
