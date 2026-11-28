"""Computed tomography (CT) results model."""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, BeforeValidator

from lc_cvd_risk.data._utils import to_identifier, to_iso_date


class CTResult(BaseModel):
    """Results of a computed tomography study."""

    study_uid: Annotated[str, BeforeValidator(to_identifier)]
    patient_identifier: Annotated[str, BeforeValidator(to_identifier)]
    study_date: Annotated[str, BeforeValidator(to_iso_date)]


# TODO(@rilshok): aorta: Aorta
# TODO(@rilshok): pulmonary_trunk: PulmonaryTrunk
# TODO(@rilshok): coronary_calcium: CoronaryCalcium
# TODO(@rilshok): epicardial_fat: EpicardialFat
# TODO(@rilshok): paracardial_fat: ParacardialFat
