"""Analyses: measurements and the findings derived from them."""

from __future__ import annotations

from typing import Annotated, Self

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from lc_cvd_risk.data.dtype import (
    CACDRS,
    ICD10,
    AorticExpansion,
    MetastasisM,
    NodeN,
    Presence,
    Stage,
    TumorMorphology,
    TumorT,
)
from lc_cvd_risk.data.utils import to_presence


class Analysis(BaseModel):
    """Base of any analysis: a measurement and the findings derived from it."""

    model_config = ConfigDict(frozen=True)

    days_since_birth: Annotated[int, Field(ge=0, le=45_000)]


class Aorta(Analysis):
    """Aorta measurements and the findings derived from them.

    A diameter is `None` if its segment is not measured.
    """

    ascending_diameter_mm: Annotated[float, Field(ge=10, le=200)] | None = None
    descending_diameter_mm: Annotated[float, Field(ge=10, le=200)] | None = None
    abdominal_diameter_mm: Annotated[float, Field(ge=5, le=300)] | None = None

    @property
    def ascending_expansion(self) -> AorticExpansion:
        """Ascending aorta: dilation at 40-50 mm, aneurysm above 50 mm."""
        if self.ascending_diameter_mm is None:
            return AorticExpansion.UNKNOWN
        return AorticExpansion.from_diameter(self.ascending_diameter_mm, 40.0, 50.0)

    @property
    def descending_expansion(self) -> AorticExpansion:
        """Descending thoracic aorta: dilation at 31-40 mm, aneurysm above 40 mm."""
        if self.descending_diameter_mm is None:
            return AorticExpansion.UNKNOWN
        return AorticExpansion.from_diameter(self.descending_diameter_mm, 31.0, 40.0)

    @property
    def abdominal_expansion(self) -> AorticExpansion:
        """Abdominal aorta: dilation at 25-30 mm, aneurysm above 30 mm."""
        if self.abdominal_diameter_mm is None:
            return AorticExpansion.UNKNOWN
        return AorticExpansion.from_diameter(self.abdominal_diameter_mm, 25.0, 30.0)

    @property
    def severity(self) -> AorticExpansion:
        """Worst expansion grade over all aortic segments.

        A found dilation or aneurysm is returned even if a segment is not measured;
        `unknown` if no expansion is found and a segment is not measured.
        """
        expansions = self._expansions()
        if AorticExpansion.ANEURYSM in expansions:
            return AorticExpansion.ANEURYSM
        if AorticExpansion.DILATION in expansions:
            return AorticExpansion.DILATION
        if AorticExpansion.UNKNOWN in expansions:
            return AorticExpansion.UNKNOWN
        return AorticExpansion.NORMAL

    @property
    def aneurysm(self) -> Presence | None:
        """Whether any aortic segment has an aneurysm, `None` if not assessable."""
        return self._presence(AorticExpansion.ANEURYSM)

    @property
    def aneurysm_with_dilation(self) -> Presence | None:
        """Whether any aortic segment has a dilation or an aneurysm.

        `None` if neither is found and a segment is not measured.
        """
        return self._presence(AorticExpansion.DILATION, AorticExpansion.ANEURYSM)

    def _expansions(self) -> tuple[AorticExpansion, ...]:
        """Expansion grades of all segments."""
        return (
            self.ascending_expansion,
            self.descending_expansion,
            self.abdominal_expansion,
        )

    def _presence(self, *grades: AorticExpansion) -> Presence | None:
        """Whether any segment has one of `grades`, `None` if not assessable."""
        expansions = self._expansions()
        if any(grade in expansions for grade in grades):
            return Presence.YES
        if AorticExpansion.UNKNOWN in expansions:
            return None
        return Presence.NO


class PulmonaryTrunk(Analysis):
    """Pulmonary trunk measurements and the findings derived from them."""

    diameter_mm: Annotated[float, Field(ge=5, le=200)]


class PulmonaryAorticIndex(Analysis):
    """Pulmonary-aortic index: pulmonary trunk over ascending aorta diameter."""

    value: Annotated[float, Field(ge=0.05, le=10)]

    @property
    def above_0_9(self) -> Presence:
        """Whether the pulmonary-aortic index is above 0.9."""
        is_high = self.value > 0.9
        return Presence.YES if is_high else Presence.NO

    @classmethod
    def calculate(
        cls,
        pulmonary_trunk_diameter_mm: float,
        ascending_aorta_diameter_mm: float,
        days_since_birth: int,
    ) -> Self:
        """Calculate the index from the two diameters.

        Args:
            pulmonary_trunk_diameter_mm: Pulmonary trunk diameter in millimeters.
            ascending_aorta_diameter_mm: Ascending aorta diameter in millimeters.
            days_since_birth: Days from the birth of the person to the measurement.

        Returns:
            The index of `pulmonary_trunk_diameter_mm` over
            `ascending_aorta_diameter_mm`.
        """
        value = pulmonary_trunk_diameter_mm / ascending_aorta_diameter_mm
        return cls(value=value, days_since_birth=days_since_birth)


class CoronaryCalcium(Analysis):
    """Coronary calcium measurements and the findings derived from them."""

    agatston_score: Annotated[float, Field(ge=0, le=20_000)]

    @property
    def cac_drs(self) -> CACDRS:
        """CAC-DRS category derived from the Agatston score."""
        return CACDRS.from_agatston(self.agatston_score)

    @property
    def calcium(self) -> Presence:
        """Whether any coronary calcium is detected."""
        return Presence.YES if self.cac_drs is not CACDRS.A0 else Presence.NO


class EpicardialFat(Analysis):
    """Epicardial fat measurements and the findings derived from them."""

    volume_ml: Annotated[float, Field(ge=1, le=1_000)]

    @property
    def volume_ge_125_ml(self) -> Presence:
        """Whether the epicardial fat volume is at least 125 ml."""
        is_large = self.volume_ml >= 125
        return Presence.YES if is_large else Presence.NO


class ParacardialFat(Analysis):
    """Paracardial fat measurements and the findings derived from them."""

    volume_ml: Annotated[float, Field(ge=1, le=3_000)]

    @property
    def volume_ge_200_ml(self) -> Presence:
        """Whether the paracardial fat volume is at least 200 ml."""
        is_large = self.volume_ml >= 200
        return Presence.YES if is_large else Presence.NO


class Diagnosis(Analysis):
    """Diagnosis of a disease."""

    disease: ICD10
    description: str


class TumorHistology(Analysis):
    """Histological examination of a tumor."""

    morphology: TumorMorphology


class TumorStaging(Analysis):
    """TNM categories and stage of a malignant tumor."""

    t: TumorT
    n: NodeN
    m: MetastasisM
    stage: Stage

    @property
    def t_number(self) -> int | None:
        """Number of the primary tumor category, `None` if not assessable."""
        if self.t is TumorT.TX:
            return None
        return int(self.t.removeprefix("T"))

    @property
    def distant_metastases(self) -> Presence | None:
        """Whether distant metastases are present, `None` if not assessable."""
        if self.m is MetastasisM.MX:
            return None
        return Presence.YES if self.m is MetastasisM.M1 else Presence.NO


class PriorSurgery(Analysis):
    """Whether a surgery was performed before the CT study."""

    performed: Annotated[Presence, BeforeValidator(to_presence)]


class PD1InhibitorTherapy(Analysis):
    """Whether PD-1 inhibitors were used in the treatment."""

    used: Annotated[Presence, BeforeValidator(to_presence)]


class Death(Analysis):
    """Death and its cause."""

    cause: ICD10


class CT(Analysis):
    """Computed tomography study and the analyses made on it."""

    aorta: Aorta | None = None
    pulmonary_trunk: PulmonaryTrunk | None = None
    coronary_calcium: CoronaryCalcium | None = None
    epicardial_fat: EpicardialFat | None = None
    paracardial_fat: ParacardialFat | None = None

    @property
    def pulmonary_aortic_index(self) -> PulmonaryAorticIndex | None:
        """Pulmonary-aortic index, if both of its diameters are measured."""
        if self.pulmonary_trunk is None or self.aorta is None:
            return None
        ascending_diameter_mm = self.aorta.ascending_diameter_mm
        if ascending_diameter_mm is None:
            return None
        return PulmonaryAorticIndex.calculate(
            self.pulmonary_trunk.diameter_mm,
            ascending_diameter_mm,
            self.days_since_birth,
        )
