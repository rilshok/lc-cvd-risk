"""Timeline: entries known a number of days from a reference date."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Annotated

from pydantic import BaseModel, BeforeValidator

from lc_cvd_risk.data._utils import to_iso_date


class Entry[ValueT](BaseModel):
    """Value obtained a number of days from a reference date, negative if before."""

    date: Annotated[str, BeforeValidator(to_iso_date)]
    days: int
    value: ValueT

    @property
    def entry_date(self) -> str:
        """ISO date on which the value is obtained."""
        reference = datetime.fromisoformat(self.date).date()
        return (reference + timedelta(days=self.days)).isoformat()
