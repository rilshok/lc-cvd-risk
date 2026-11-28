"""Person and patient models."""

from __future__ import annotations

from base64 import b32encode
from hashlib import blake2b, sha256
from secrets import token_hex
from typing import Annotated

from mimesis import Person as _MimesisPerson
from mimesis.enums import Gender as _MimesisGender
from pydantic import BaseModel, BeforeValidator, ConfigDict

from lc_cvd_risk.data._utils import to_gender, to_identifier, to_iso_date
from lc_cvd_risk.data.dtype import Gender, Residence

_IDENTIFIER_BYTES = 10
# Hashes live only within a process, so a per-process secret keeps them stable.
_HASH_SECRET = token_hex(16)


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
    """Personal data of a person, equal to another if their identifiers match."""

    model_config = ConfigDict(frozen=True)

    insurance_number: Annotated[str, BeforeValidator(to_identifier)]
    first_name: str
    middle_name: str
    last_name: str
    gender: Annotated[Gender, BeforeValidator(to_gender)]
    birth_date: Annotated[str, BeforeValidator(to_iso_date)]
    district: str
    locality: str
    residence: Residence

    def identifier(self, secret: str) -> str:
        """Derive a pseudonymous identifier of the person.

        Args:
            secret: Secret that keys the hash, the same for all persons of a dataset.

        Returns:
            Base32 of the 80-bit hash of the full name, gender and birth date.

        Raises:
            ValueError: If `secret` is empty.
        """
        if not secret:
            msg = "secret must not be empty"
            raise ValueError(msg)
        key = blake2b(secret.encode("utf-8"), digest_size=32).digest()
        parts = (
            self.last_name,
            self.first_name,
            self.middle_name,
            self.gender,
            self.birth_date,
        )
        normalized = [part.strip().lower() for part in parts]
        message = "\x1f".join(normalized).encode("utf-8")
        digest = blake2b(message, digest_size=_IDENTIFIER_BYTES, key=key).digest()
        return b32encode(digest).decode("ascii").rstrip("=")

    def export(self, secret: str) -> dict[str, object]:
        """Export the person as a plain dictionary with its identifier.

        Args:
            secret: Secret that keys the identifier hash.

        Returns:
            Fields with enums as their string values, and the `identifier`
            derived from `secret`.
        """
        return {"identifier": self.identifier(secret), **self.model_dump(mode="json")}

    def to_patient(self, secret: str) -> Patient:
        """Derive the pseudonymous patient of the person.

        Args:
            secret: Secret that keys the identifier hash.

        Returns:
            Patient with the identifier derived from `secret` and the same gender.
        """
        identifier = self.identifier(secret)
        return Patient(identifier=identifier, gender=self.gender)

    def __eq__(self, other: object) -> bool:
        """Whether `other` is a person with the same identifier."""
        if not isinstance(other, Person):
            return NotImplemented
        return self.identifier(_HASH_SECRET) == other.identifier(_HASH_SECRET)

    def __hash__(self) -> int:
        """Hash of the identifier, consistent with `__eq__`."""
        return hash(self.identifier(_HASH_SECRET))
