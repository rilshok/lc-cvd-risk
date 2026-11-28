"""Computed tomography (CT) results model."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, BeforeValidator

from lc_cvd_risk.data._utils import to_identifier, to_iso_date
from lc_cvd_risk.data.dtype import Presence


class CTObservation(BaseModel):
    """Observation made on a computed tomography study."""

    study_uid: Annotated[str, BeforeValidator(to_identifier)]


class CTMetadata(CTObservation):
    """Metadata describing a computed tomography study."""

    patient_identifier: Annotated[str, BeforeValidator(to_identifier)]
    study_date: Annotated[str, BeforeValidator(to_iso_date)]


class AorticExpansion(StrEnum):
    """Expansion grade of an aortic segment."""

    NONE = "none"
    DILATION = "dilation"
    ANEURYSM = "aneurysm"

    @classmethod
    def from_diameter(
        cls,
        diameter_mm: float,
        dilation_mm: float,
        aneurysm_mm: float,
    ) -> AorticExpansion:
        """Grade a segment: dilation from `dilation_mm`, aneurysm over `aneurysm_mm`."""
        if diameter_mm > aneurysm_mm:
            return cls.ANEURYSM
        if diameter_mm >= dilation_mm:
            return cls.DILATION
        return cls.NONE


class CTAortaResult(CTObservation):
    """Aorta findings of a computed tomography study."""

    ascending_diameter_mm: float
    descending_diameter_mm: float
    abdominal_diameter_mm: float

    @property
    def ascending_expansion(self) -> AorticExpansion:
        """Ascending aorta: dilation at 40-50 mm, aneurysm above 50 mm."""
        return AorticExpansion.from_diameter(self.ascending_diameter_mm, 40.0, 50.0)

    @property
    def descending_expansion(self) -> AorticExpansion:
        """Descending thoracic aorta: dilation at 31-40 mm, aneurysm above 40 mm."""
        return AorticExpansion.from_diameter(self.descending_diameter_mm, 31.0, 40.0)

    @property
    def abdominal_expansion(self) -> AorticExpansion:
        """Abdominal aorta: dilation at 25-30 mm, aneurysm above 30 mm."""
        return AorticExpansion.from_diameter(self.abdominal_diameter_mm, 25.0, 30.0)

    @property
    def severity(self) -> AorticExpansion:
        """Worst expansion grade over all aortic segments."""
        order = (
            AorticExpansion.NONE,
            AorticExpansion.DILATION,
            AorticExpansion.ANEURYSM,
        )
        return max(
            self.ascending_expansion,
            self.descending_expansion,
            self.abdominal_expansion,
            key=order.index,
        )

    @property
    def aneurysm(self) -> Presence:
        """Whether any aortic segment has an aneurysm."""
        return (
            Presence.YES if self.severity is AorticExpansion.ANEURYSM else Presence.NO
        )

    @property
    def aneurysm_with_dilation(self) -> Presence:
        """Whether any aortic segment has a dilation or an aneurysm."""
        return (
            Presence.YES if self.severity is not AorticExpansion.NONE else Presence.NO
        )


class CTPulmonaryTrunkResult(CTObservation):
    """Pulmonary trunk findings of a computed tomography study."""

    diameter_mm: float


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


class CTCoronaryCalciumResult(CTObservation):
    """Coronary calcium findings of a computed tomography study."""

    agatston_score: float

    @property
    def cac_drs(self) -> CACDRS:
        """CAC-DRS category derived from the Agatston score."""
        return CACDRS.from_agatston(self.agatston_score)

    @property
    def calcium(self) -> Presence:
        """Whether any coronary calcium is detected."""
        return Presence.YES if self.cac_drs is not CACDRS.A0 else Presence.NO


# TODO(@rilshok): epicardial_fat: EpicardialFat
# TODO(@rilshok): paracardial_fat: ParacardialFat
