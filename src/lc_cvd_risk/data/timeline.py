"""Timeline: entries known a number of days from the birth of a person."""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, Field


class Entry[ValueT](BaseModel):
    """Value obtained a number of days from the birth of a person."""

    days_since_birth: Annotated[int, Field(ge=0, le=45_000)]
    value: ValueT
