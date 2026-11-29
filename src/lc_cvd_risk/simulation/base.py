"""Base of simulations: analyses at any day of life, given observations."""

from __future__ import annotations

from abc import ABC, abstractmethod
from operator import attrgetter
from typing import TYPE_CHECKING

from lc_cvd_risk.data.analysis import Analysis

if TYPE_CHECKING:
    from collections.abc import Iterable


class Simulation[T: Analysis](ABC):
    """Analysis at any day of life, simulated from observed analyses."""

    def __init__(self, observations: Iterable[T]) -> None:
        """Create a simulation from `observations`, sorted by time."""
        self.observations = sorted(observations, key=attrgetter("days_since_birth"))

    @abstractmethod
    def __call__(self, day: int) -> T:
        """Simulated analysis at `day` since birth."""
