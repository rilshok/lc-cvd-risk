"""Plausible aortic diameters over the life span, given observations.

A patient keeps a position within the normal corridor of each segment, so that a
diameter grows with age and levels off as the norm does. A measured segment
keeps the mean position of its observations, an unmeasured one follows the
build of the patient, which all segments share. What the corridor leaves of an
observation is a dilation, acquired over the years before it and kept after.
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from itertools import pairwise
import math
from statistics import fmean
from typing import TYPE_CHECKING, Final

from lc_cvd_risk.data.analysis import Aorta
from lc_cvd_risk.data.dtype import Gender
from lc_cvd_risk.simulation.base import Simulation

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from matplotlib.axes import Axes

# Normal diameters by age on non-contrast CT, pooled over sex.
# 5th percentile.
AORTA_NORM_LOWER: Final[list[Aorta]] = [
    Aorta(
        days_since_birth=0,
        ascending_diameter_mm=7.0,
        descending_diameter_mm=4.5,
        abdominal_diameter_mm=3.5,
    ),
    Aorta(
        days_since_birth=1826,
        ascending_diameter_mm=13.0,
        descending_diameter_mm=9.0,
        abdominal_diameter_mm=6.0,
    ),
    Aorta(
        days_since_birth=3652,
        ascending_diameter_mm=16.5,
        descending_diameter_mm=11.0,
        abdominal_diameter_mm=8.0,
    ),
    Aorta(
        days_since_birth=5479,
        ascending_diameter_mm=20.0,
        descending_diameter_mm=13.5,
        abdominal_diameter_mm=10.0,
    ),
    Aorta(
        days_since_birth=7305,
        ascending_diameter_mm=22.5,
        descending_diameter_mm=16.0,
        abdominal_diameter_mm=11.5,
    ),
    Aorta(
        days_since_birth=9131,
        ascending_diameter_mm=23.5,
        descending_diameter_mm=17.0,
        abdominal_diameter_mm=12.5,
    ),
    Aorta(
        days_since_birth=10958,
        ascending_diameter_mm=24.5,
        descending_diameter_mm=18.0,
        abdominal_diameter_mm=13.0,
    ),
    Aorta(
        days_since_birth=12784,
        ascending_diameter_mm=25.5,
        descending_diameter_mm=18.5,
        abdominal_diameter_mm=13.5,
    ),
    Aorta(
        days_since_birth=14610,
        ascending_diameter_mm=26.0,
        descending_diameter_mm=19.0,
        abdominal_diameter_mm=14.0,
    ),
    Aorta(
        days_since_birth=16436,
        ascending_diameter_mm=26.5,
        descending_diameter_mm=19.5,
        abdominal_diameter_mm=14.0,
    ),
    Aorta(
        days_since_birth=18262,
        ascending_diameter_mm=27.0,
        descending_diameter_mm=20.0,
        abdominal_diameter_mm=14.5,
    ),
    Aorta(
        days_since_birth=20089,
        ascending_diameter_mm=27.5,
        descending_diameter_mm=20.5,
        abdominal_diameter_mm=14.5,
    ),
    Aorta(
        days_since_birth=21915,
        ascending_diameter_mm=28.0,
        descending_diameter_mm=21.5,
        abdominal_diameter_mm=15.0,
    ),
    Aorta(
        days_since_birth=23741,
        ascending_diameter_mm=29.0,
        descending_diameter_mm=22.0,
        abdominal_diameter_mm=15.0,
    ),
    Aorta(
        days_since_birth=25568,
        ascending_diameter_mm=29.5,
        descending_diameter_mm=23.0,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=27394,
        ascending_diameter_mm=30.0,
        descending_diameter_mm=23.5,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=29220,
        ascending_diameter_mm=30.5,
        descending_diameter_mm=24.0,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=31046,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=32872,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=34699,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=36525,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=38351,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=40178,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=42004,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=43830,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=45000,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=15.5,
    ),
]

# 95th percentile.
AORTA_NORM_UPPER: Final[list[Aorta]] = [
    Aorta(
        days_since_birth=0,
        ascending_diameter_mm=11.0,
        descending_diameter_mm=8.0,
        abdominal_diameter_mm=5.5,
    ),
    Aorta(
        days_since_birth=1826,
        ascending_diameter_mm=19.0,
        descending_diameter_mm=13.0,
        abdominal_diameter_mm=9.5,
    ),
    Aorta(
        days_since_birth=3652,
        ascending_diameter_mm=23.5,
        descending_diameter_mm=16.0,
        abdominal_diameter_mm=12.0,
    ),
    Aorta(
        days_since_birth=5479,
        ascending_diameter_mm=27.0,
        descending_diameter_mm=19.5,
        abdominal_diameter_mm=15.0,
    ),
    Aorta(
        days_since_birth=7305,
        ascending_diameter_mm=31.0,
        descending_diameter_mm=22.5,
        abdominal_diameter_mm=17.0,
    ),
    Aorta(
        days_since_birth=9131,
        ascending_diameter_mm=32.5,
        descending_diameter_mm=23.5,
        abdominal_diameter_mm=17.5,
    ),
    Aorta(
        days_since_birth=10958,
        ascending_diameter_mm=33.5,
        descending_diameter_mm=24.5,
        abdominal_diameter_mm=18.0,
    ),
    Aorta(
        days_since_birth=12784,
        ascending_diameter_mm=35.0,
        descending_diameter_mm=25.5,
        abdominal_diameter_mm=18.5,
    ),
    Aorta(
        days_since_birth=14610,
        ascending_diameter_mm=36.0,
        descending_diameter_mm=26.0,
        abdominal_diameter_mm=19.5,
    ),
    Aorta(
        days_since_birth=16436,
        ascending_diameter_mm=37.0,
        descending_diameter_mm=27.0,
        abdominal_diameter_mm=20.5,
    ),
    Aorta(
        days_since_birth=18262,
        ascending_diameter_mm=38.0,
        descending_diameter_mm=28.0,
        abdominal_diameter_mm=21.0,
    ),
    Aorta(
        days_since_birth=20089,
        ascending_diameter_mm=39.0,
        descending_diameter_mm=29.0,
        abdominal_diameter_mm=21.5,
    ),
    Aorta(
        days_since_birth=21915,
        ascending_diameter_mm=40.0,
        descending_diameter_mm=30.0,
        abdominal_diameter_mm=22.0,
    ),
    Aorta(
        days_since_birth=23741,
        ascending_diameter_mm=41.0,
        descending_diameter_mm=31.0,
        abdominal_diameter_mm=23.5,
    ),
    Aorta(
        days_since_birth=25568,
        ascending_diameter_mm=42.0,
        descending_diameter_mm=32.0,
        abdominal_diameter_mm=24.5,
    ),
    Aorta(
        days_since_birth=27394,
        ascending_diameter_mm=43.0,
        descending_diameter_mm=33.0,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=29220,
        ascending_diameter_mm=43.5,
        descending_diameter_mm=34.0,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=31046,
        ascending_diameter_mm=44.0,
        descending_diameter_mm=34.5,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=32872,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=35.0,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=34699,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=35.0,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=36525,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=35.0,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=38351,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=35.0,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=40178,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=35.0,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=42004,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=35.0,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=43830,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=35.0,
        abdominal_diameter_mm=25.0,
    ),
    Aorta(
        days_since_birth=45000,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=35.0,
        abdominal_diameter_mm=25.0,
    ),
]


@dataclass(frozen=True, slots=True)
class Segment:
    """Aortic segment and the parameters of its diameter."""

    field: str
    sex_gap_mm: float  # Men minus women in adults (Framingham, Rotterdam).
    # SD due to body size in adults: Framingham slope per m2 of body surface area
    # times its within-sex SD of 0.18 m2.
    body_sd_mm: float
    # Years over which a dilation is acquired: abdominal and descending aneurysms
    # grow 1-3 mm/year (RESCAN), ascending ones 0.1-0.4 mm/year.
    onset_years: float


SEGMENTS: Final = (
    Segment("ascending_diameter_mm", 2.5, 1.0, 20),
    Segment("descending_diameter_mm", 2.7, 0.86, 10),
    Segment("abdominal_diameter_mm", 2.6, 0.58, 10),
)

_DAYS_PER_YEAR: Final = 365.25
_MAX_DIAMETERS: Final = {
    segment: Aorta.model_json_schema()["properties"][segment.field]["anyOf"][0][
        "maximum"
    ]
    for segment in SEGMENTS
}
_Z_90: Final = 1.6449  # The corridor spans +-_Z_90 SD of the normal diameter.


class _Curve:
    """Smooth monotone curve through knots: Fritsch-Carlson cubic interpolation."""

    def __init__(self, knots: Sequence[float], values: Sequence[float]) -> None:
        """Create the curve through `values` at increasing `knots`."""
        self.knots, self.values = list(knots), list(values)
        steps = [end - start for start, end in pairwise(knots)]
        secants = [
            (end - start) / step
            for (start, end), step in zip(pairwise(values), steps, strict=True)
        ]
        self.slopes = [secants[0]]
        for (before, after), (left, right) in zip(
            pairwise(steps), pairwise(secants), strict=True
        ):
            weights = (2 * after + before, after + 2 * before)
            harmonic = (
                sum(weights) / (weights[0] / left + weights[1] / right)
                if left * right > 0
                else 0.0
            )
            self.slopes.append(harmonic)
        self.slopes.append(secants[-1])

    def __call__(self, knot: float) -> float:
        """Value of the curve at `knot`."""
        index = min(max(bisect_right(self.knots, knot), 1), len(self.knots) - 1) - 1
        step = self.knots[index + 1] - self.knots[index]
        t = (knot - self.knots[index]) / step
        return (
            (1 + 2 * t) * (1 - t) ** 2 * self.values[index]
            + t * (1 - t) ** 2 * step * self.slopes[index]
            + t**2 * (3 - 2 * t) * self.values[index + 1]
            + t**2 * (t - 1) * step * self.slopes[index + 1]
        )


_BOUNDS: Final = {
    segment: tuple(
        _Curve(
            [norm.days_since_birth for norm in corridor],
            [getattr(norm, segment.field) for norm in corridor],
        )
        for corridor in (AORTA_NORM_LOWER, AORTA_NORM_UPPER)
    )
    for segment in SEGMENTS
}


@dataclass(frozen=True, slots=True)
class _Norm:
    """Normal diameter of a segment at a day, mm."""

    mean: float
    sd: float
    loading: float  # Correlation with the build of the patient: sex and body size.

    def position(self, diameter: float) -> float:
        """Position of `diameter`, in SD from the mean."""
        return (diameter - self.mean) / self.sd

    def diameter(self, position: float) -> float:
        """Diameter at `position`, in SD from the mean."""
        return self.mean + position * self.sd


def _norm(segment: Segment, day: float, gender: Gender | None) -> _Norm:
    """Normal diameter of `segment` at `day`, for `gender` if it is known.

    Args:
        segment: Aortic segment.
        day: Day since birth.
        gender: Gender of the patient, `None` if unknown.

    Returns:
        Norm whose sexes differ from 10 years on, fully from 20, and whose body
        size explains a fixed share of the spread in children, a fixed SD in
        adults.
    """
    lower, upper = _BOUNDS[segment]
    mean = (lower(day) + upper(day)) / 2
    sd = (upper(day) - lower(day)) / (2 * _Z_90)
    adult = 20 * _DAYS_PER_YEAR
    growth = min(2 * _Z_90 * sd / (upper(adult) - lower(adult)), 1.0)
    body = segment.body_sd_mm * growth
    puberty = min(max(day / _DAYS_PER_YEAR / 10 - 1, 0.0), 1.0)
    half_gap = segment.sex_gap_mm / 2 * puberty
    if gender is None:
        return _Norm(mean, sd, math.hypot(half_gap, body) / sd)
    sign = 1 if gender is Gender.MALE else -1
    sd = math.sqrt(sd**2 - half_gap**2)
    return _Norm(mean + sign * half_gap, sd, body / sd)


def _onset(segment: Segment, days: float) -> float:
    """Share of a dilation of `segment` acquired `days` after it is observed.

    Args:
        segment: Aortic segment.
        days: Days since the dilation is observed, negative before.

    Returns:
        Share that rises smoothly from none to the whole before the observation,
        with no growth after it, as nothing shows that the dilation goes on.
    """
    years = min(days, 0) / _DAYS_PER_YEAR
    return math.exp(-((years / segment.onset_years) ** 2))


@dataclass(frozen=True, slots=True)
class _Track:
    """Diameter of a segment relative to its norm over the life span."""

    position: float  # Within the corridor, in SD from the mean.
    dilation: float = 0.0  # Excess over the corridor, mm.
    day: int = 0  # Day by which the dilation is acquired.

    def __call__(self, segment: Segment, day: int, gender: Gender | None) -> float:
        """Diameter of `segment` at `day` for `gender`, mm."""
        normal = _norm(segment, day, gender).diameter(self.position)
        return normal + self.dilation * _onset(segment, day - self.day)


def _fit(
    segment: Segment,
    observed: Sequence[tuple[int, float]],
    gender: Gender | None,
) -> _Track:
    """Track of `segment` through its `observed` days and diameters.

    Args:
        segment: Aortic segment.
        observed: Days and diameters, by day.
        gender: Gender of the patient, `None` if unknown.

    Returns:
        Track at the mean position of the observations within the corridor, with
        a dilation fitted by least squares to what the corridor leaves of them.
    """
    days, values = zip(*observed, strict=True)
    norms = [_norm(segment, day, gender) for day in days]
    position = min(max(fmean(map(_Norm.position, norms, values)), -_Z_90), _Z_90)
    excesses = [
        value - norm.diameter(position)
        for norm, value in zip(norms, values, strict=True)
    ]
    shapes = [_onset(segment, day - days[-1]) for day in days]
    dilation = math.sumprod(shapes, excesses) / math.sumprod(shapes, shapes)
    return _Track(position, max(dilation, 0.0), days[-1])


class AortaSimulation(Simulation[Aorta]):
    """Plausible aortic diameters at any day, given observed ones.

    Without observations they are the mean normal ones.
    """

    def __init__(
        self,
        observations: Iterable[Aorta],
        gender: Gender | None = None,
    ) -> None:
        """Create a simulation from `observations` of a patient of `gender`."""
        super().__init__(observations)
        self.gender = gender
        self._tracks: dict[Segment, _Track] = {}
        for segment in SEGMENTS:
            observed = [
                (obs.days_since_birth, value)
                for obs in self.observations
                if (value := getattr(obs, segment.field)) is not None
            ]
            if observed:
                self._tracks[segment] = _fit(segment, observed, gender)
        # Segments share the build of the patient: a position is its loading times
        # the build plus a part of its own. The build, in SD, is regressed on the
        # measured positions, and an unmeasured segment takes its share of it.
        precision, build = 1.0, 0.0
        for segment, track in self._tracks.items():
            loading = _norm(segment, track.day, gender).loading
            precision += loading**2 / (1 - loading**2)
            build += loading * track.position / (1 - loading**2)
        last = max((obs.days_since_birth for obs in self.observations), default=0)
        for segment in SEGMENTS:
            loading = _norm(segment, last, gender).loading
            self._tracks.setdefault(segment, _Track(loading * build / precision))

    def __call__(self, day: int) -> Aorta:
        """Simulated aortic diameters at `day` since birth."""
        diameters = {
            segment.field: min(
                track(segment, day, self.gender), _MAX_DIAMETERS[segment]
            )
            for segment, track in self._tracks.items()
        }
        return Aorta(days_since_birth=day, **diameters)

    def preview(self, ax: Axes | None = None) -> Axes:
        """Plot the simulated diameters over the 90 % normal range by age.

        Args:
            ax: Axes to plot on; new ones if `None`.

        Returns:
            Axes with the plot.
        """
        import matplotlib.pyplot as plt  # ruff: ignore[import-outside-top-level]

        if ax is None:
            _, ax = plt.subplots(figsize=(10, 6))
        end = AORTA_NORM_LOWER[-1].days_since_birth
        observed = {obs.days_since_birth for obs in self.observations}
        days = sorted({*range(0, end, 365), end, *observed})
        years = [day / _DAYS_PER_YEAR for day in days]
        simulated = [self(day) for day in days]
        for index, segment in enumerate(SEGMENTS):
            color = f"C{index}"
            norms = [_norm(segment, day, self.gender) for day in days]
            ax.fill_between(
                years,
                [norm.diameter(-_Z_90) for norm in norms],
                [norm.diameter(_Z_90) for norm in norms],
                color=color,
                alpha=0.15,
                linewidth=0,
            )
            ax.plot(
                years,
                [getattr(aorta, segment.field) for aorta in simulated],
                color=color,
                label=segment.field.removesuffix("_diameter_mm"),
            )
            points = [
                (obs.days_since_birth / _DAYS_PER_YEAR, value)
                for obs in self.observations
                if (value := getattr(obs, segment.field)) is not None
            ]
            if points:
                ax.scatter(
                    *zip(*points, strict=True),
                    color=color,
                    edgecolors="black",
                    zorder=3,
                )
        ax.set(xlabel="Age, years", ylabel="Diameter, mm")
        ax.grid(visible=True, alpha=0.3)
        ax.legend(title="Shaded: 90 % normal range")
        return ax
