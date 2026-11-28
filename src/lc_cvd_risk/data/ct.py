"""Computed tomography (CT) results model."""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, BeforeValidator

from lc_cvd_risk.data._utils import to_identifier, to_iso_date
from lc_cvd_risk.data.analysis import (
    Aorta,
    CoronaryCalcium,
    EpicardialFat,
    ParacardialFat,
    PulmonaryTrunk,
)


class CT(BaseModel):
    """Observation made on a computed tomography study."""

    study_uid: Annotated[str, BeforeValidator(to_identifier)]


class MetadataCT(CT):
    """Metadata describing a computed tomography study."""

    patient_identifier: Annotated[str, BeforeValidator(to_identifier)]
    study_date: Annotated[str, BeforeValidator(to_iso_date)]


class AortaCT(CT, Aorta):
    """Aorta analysis of a computed tomography study."""


class PulmonaryTrunkCT(CT, PulmonaryTrunk):
    """Pulmonary trunk analysis of a computed tomography study."""


class CoronaryCalciumCT(CT, CoronaryCalcium):
    """Coronary calcium analysis of a computed tomography study."""


class EpicardialFatCT(CT, EpicardialFat):
    """Epicardial fat analysis of a computed tomography study."""


class ParacardialFatCT(CT, ParacardialFat):
    """Paracardial fat analysis of a computed tomography study."""
