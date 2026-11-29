"""Plausible aortic diameters over the life span, given observations.

A diameter deviates from the mean by steps accrued over the years, as the normal
corridor widens: it keeps its deviation after an observation, and before it
shrinks back towards the mean, where all children are. A measured segment takes
the mean position of its observations, an unmeasured one follows the build of
the patient, which all segments share. What the corridor leaves of an
observation is a dilation, acquired over the years before it and kept after.
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from itertools import accumulate, groupby, pairwise
import math
from operator import itemgetter
from statistics import fmean
from typing import TYPE_CHECKING, Final

from lc_cvd_risk.data.analysis import Aorta
from lc_cvd_risk.data.dtype import AorticExpansion, Gender
from lc_cvd_risk.simulation.base import Simulation

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from matplotlib.axes import Axes

# Normal diameters by age on non-contrast CT, pooled over sex: least-squares
# concave fits to the published percentiles, so that growth only slows down.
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
        descending_diameter_mm=8.85,
        abdominal_diameter_mm=6.0,
    ),
    Aorta(
        days_since_birth=3652,
        ascending_diameter_mm=16.5,
        descending_diameter_mm=11.2,
        abdominal_diameter_mm=8.0,
    ),
    Aorta(
        days_since_birth=5479,
        ascending_diameter_mm=20.0,
        descending_diameter_mm=13.55,
        abdominal_diameter_mm=10.0,
    ),
    Aorta(
        days_since_birth=7305,
        ascending_diameter_mm=22.5,
        descending_diameter_mm=15.9,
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
        descending_diameter_mm=17.75,
        abdominal_diameter_mm=13.0,
    ),
    Aorta(
        days_since_birth=12784,
        ascending_diameter_mm=25.37,
        descending_diameter_mm=18.37,
        abdominal_diameter_mm=13.5,
    ),
    Aorta(
        days_since_birth=14610,
        ascending_diameter_mm=25.94,
        descending_diameter_mm=18.99,
        abdominal_diameter_mm=13.89,
    ),
    Aorta(
        days_since_birth=16436,
        ascending_diameter_mm=26.51,
        descending_diameter_mm=19.61,
        abdominal_diameter_mm=14.14,
    ),
    Aorta(
        days_since_birth=18262,
        ascending_diameter_mm=27.08,
        descending_diameter_mm=20.23,
        abdominal_diameter_mm=14.39,
    ),
    Aorta(
        days_since_birth=20089,
        ascending_diameter_mm=27.65,
        descending_diameter_mm=20.85,
        abdominal_diameter_mm=14.64,
    ),
    Aorta(
        days_since_birth=21915,
        ascending_diameter_mm=28.22,
        descending_diameter_mm=21.47,
        abdominal_diameter_mm=14.89,
    ),
    Aorta(
        days_since_birth=23741,
        ascending_diameter_mm=28.79,
        descending_diameter_mm=22.09,
        abdominal_diameter_mm=15.14,
    ),
    Aorta(
        days_since_birth=25568,
        ascending_diameter_mm=29.36,
        descending_diameter_mm=22.71,
        abdominal_diameter_mm=15.39,
    ),
    Aorta(
        days_since_birth=27394,
        ascending_diameter_mm=29.93,
        descending_diameter_mm=23.33,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=29220,
        ascending_diameter_mm=30.46,
        descending_diameter_mm=23.95,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=31046,
        ascending_diameter_mm=30.96,
        descending_diameter_mm=24.47,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=32872,
        ascending_diameter_mm=30.96,
        descending_diameter_mm=24.47,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=34699,
        ascending_diameter_mm=30.96,
        descending_diameter_mm=24.47,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=36525,
        ascending_diameter_mm=30.96,
        descending_diameter_mm=24.47,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=38351,
        ascending_diameter_mm=30.96,
        descending_diameter_mm=24.47,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=40178,
        ascending_diameter_mm=30.96,
        descending_diameter_mm=24.47,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=42004,
        ascending_diameter_mm=30.96,
        descending_diameter_mm=24.47,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=43830,
        ascending_diameter_mm=30.96,
        descending_diameter_mm=24.47,
        abdominal_diameter_mm=15.5,
    ),
    Aorta(
        days_since_birth=45000,
        ascending_diameter_mm=30.96,
        descending_diameter_mm=24.47,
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
        descending_diameter_mm=12.92,
        abdominal_diameter_mm=9.42,
    ),
    Aorta(
        days_since_birth=3652,
        ascending_diameter_mm=23.42,
        descending_diameter_mm=16.17,
        abdominal_diameter_mm=12.17,
    ),
    Aorta(
        days_since_birth=5479,
        ascending_diameter_mm=27.17,
        descending_diameter_mm=19.42,
        abdominal_diameter_mm=14.92,
    ),
    Aorta(
        days_since_birth=7305,
        ascending_diameter_mm=30.92,
        descending_diameter_mm=22.45,
        abdominal_diameter_mm=16.61,
    ),
    Aorta(
        days_since_birth=9131,
        ascending_diameter_mm=32.42,
        descending_diameter_mm=23.4,
        abdominal_diameter_mm=17.36,
    ),
    Aorta(
        days_since_birth=10958,
        ascending_diameter_mm=33.67,
        descending_diameter_mm=24.35,
        abdominal_diameter_mm=18.11,
    ),
    Aorta(
        days_since_birth=12784,
        ascending_diameter_mm=34.92,
        descending_diameter_mm=25.3,
        abdominal_diameter_mm=18.86,
    ),
    Aorta(
        days_since_birth=14610,
        ascending_diameter_mm=36.0,
        descending_diameter_mm=26.25,
        abdominal_diameter_mm=19.61,
    ),
    Aorta(
        days_since_birth=16436,
        ascending_diameter_mm=37.0,
        descending_diameter_mm=27.2,
        abdominal_diameter_mm=20.36,
    ),
    Aorta(
        days_since_birth=18262,
        ascending_diameter_mm=38.0,
        descending_diameter_mm=28.15,
        abdominal_diameter_mm=21.11,
    ),
    Aorta(
        days_since_birth=20089,
        ascending_diameter_mm=39.0,
        descending_diameter_mm=29.1,
        abdominal_diameter_mm=21.86,
    ),
    Aorta(
        days_since_birth=21915,
        ascending_diameter_mm=40.0,
        descending_diameter_mm=30.05,
        abdominal_diameter_mm=22.61,
    ),
    Aorta(
        days_since_birth=23741,
        ascending_diameter_mm=41.0,
        descending_diameter_mm=31.0,
        abdominal_diameter_mm=23.36,
    ),
    Aorta(
        days_since_birth=25568,
        ascending_diameter_mm=42.0,
        descending_diameter_mm=31.95,
        abdominal_diameter_mm=24.11,
    ),
    Aorta(
        days_since_birth=27394,
        ascending_diameter_mm=43.0,
        descending_diameter_mm=32.9,
        abdominal_diameter_mm=24.86,
    ),
    Aorta(
        days_since_birth=29220,
        ascending_diameter_mm=43.5,
        descending_diameter_mm=33.85,
        abdominal_diameter_mm=25.05,
    ),
    Aorta(
        days_since_birth=31046,
        ascending_diameter_mm=44.0,
        descending_diameter_mm=34.49,
        abdominal_diameter_mm=25.05,
    ),
    Aorta(
        days_since_birth=32872,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=34.99,
        abdominal_diameter_mm=25.05,
    ),
    Aorta(
        days_since_birth=34699,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=34.99,
        abdominal_diameter_mm=25.05,
    ),
    Aorta(
        days_since_birth=36525,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=34.99,
        abdominal_diameter_mm=25.05,
    ),
    Aorta(
        days_since_birth=38351,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=34.99,
        abdominal_diameter_mm=25.05,
    ),
    Aorta(
        days_since_birth=40178,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=34.99,
        abdominal_diameter_mm=25.05,
    ),
    Aorta(
        days_since_birth=42004,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=34.99,
        abdominal_diameter_mm=25.05,
    ),
    Aorta(
        days_since_birth=43830,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=34.99,
        abdominal_diameter_mm=25.05,
    ),
    Aorta(
        days_since_birth=45000,
        ascending_diameter_mm=44.5,
        descending_diameter_mm=34.99,
        abdominal_diameter_mm=25.05,
    ),
]


@dataclass(frozen=True, slots=True)
class Segment:
    """Aortic segment and the parameters of its diameter."""

    field: str
    sex_gap_mm: float  # Men minus women in adults (Framingham, Rotterdam).
    # SD due to body size: Framingham slope per m2 of body surface area times its
    # within-sex SD of 0.18 m2.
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
    """Knots joined by lines, then averaged over 5 years, so as to be smooth.

    The average keeps the curve as non-decreasing and concave as the knots are.
    """

    def __init__(self, knots: Sequence[float], values: Sequence[float]) -> None:
        """Create the curve through `values` at increasing `knots`."""
        self.knots, self.values = list(knots), list(values)
        self.areas = [
            0.0,
            *accumulate(
                (start + end) / 2 * (right - left)
                for (left, right), (start, end) in zip(
                    pairwise(knots), pairwise(values), strict=True
                )
            ),
        ]

    def __call__(self, knot: float) -> float:
        """Value of the curve at `knot`."""
        half = 2.5 * _DAYS_PER_YEAR
        return (self._area(knot + half) - self._area(knot - half)) / (2 * half)

    def _area(self, knot: float) -> float:
        """Area under the lines, extended past the ends, from the first knot."""
        index = min(max(bisect_right(self.knots, knot) - 1, 0), len(self.knots) - 2)
        left, right = self.knots[index : index + 2]
        start, end = self.values[index : index + 2]
        value = start + (end - start) * (knot - left) / (right - left)
        return self.areas[index] + (start + value) / 2 * (knot - left)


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


def _moments(segment: Segment, day: float) -> tuple[float, float]:
    """Mean and SD of the normal diameter of `segment` at `day`, pooled over sex."""
    lower, upper = (bound(day) for bound in _BOUNDS[segment])
    return (lower + upper) / 2, (upper - lower) / (2 * _Z_90)


def _norm(segment: Segment, day: float, gender: Gender | None) -> _Norm:
    """Normal diameter of `segment` at `day`, for `gender` if it is known.

    Args:
        segment: Aortic segment.
        day: Day since birth.
        gender: Gender of the patient, `None` if unknown.

    Returns:
        Norm pooled over sex, or shifted and narrowed for `gender` by the shares
        of the mean and SD that sex explains at 60 years, so that it keeps the
        shape of the pooled corridor at any age.
    """
    mean, sd = _moments(segment, day)
    adult_mean, adult_sd = _moments(segment, 60 * _DAYS_PER_YEAR)
    sex = segment.sex_gap_mm / 2 / adult_sd
    body = segment.body_sd_mm / adult_sd
    if gender is None:
        return _Norm(mean, sd, math.hypot(sex, body))
    within = math.sqrt(1 - sex**2)
    shift = segment.sex_gap_mm / 2 / adult_mean
    sign = 1 if gender is Gender.MALE else -1
    return _Norm(mean * (1 + sign * shift), sd * within, body / within)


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

    position: float  # Within the corridor at `day`, in SD from the mean.
    dilation: float = 0.0  # Excess over the corridor, mm.
    day: int = 0  # Day of the position, by which the dilation is acquired.

    def __call__(self, segment: Segment, day: int, gender: Gender | None) -> float:
        """Diameter of `segment` at `day` for `gender`.

        Args:
            segment: Aortic segment.
            day: Day since birth.
            gender: Gender of the patient, `None` if unknown.

        Returns:
            Diameter, mm, whose deviation from the mean accrues in independent
            steps, so that it is expected to stay after `self.day` and to be
            smaller before it by the ratio of the variances: a correlation of
            0.9 over 14 years, as in Rotterdam.
        """
        norm = _norm(segment, day, gender)
        known = _norm(segment, self.day, gender)
        deviation = self.position * known.sd
        if day < self.day:
            deviation *= (norm.sd / known.sd) ** 2
        dilation = self.dilation * _onset(segment, day - self.day)
        return norm.mean + deviation + dilation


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
    normal = _Track(position, day=days[-1])
    excesses = [
        value - normal(segment, day, gender)
        for day, value in zip(days, values, strict=True)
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
            self._tracks.setdefault(
                segment, _Track(loading * build / precision, day=last)
            )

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
        # Ages of a dilation or an aneurysm in any segment, split midway between days.
        hatches = {AorticExpansion.DILATION: "//", AorticExpansion.ANEURYSM: "xx"}
        edges = [years[0], *(sum(pair) / 2 for pair in pairwise(years)), years[-1]]
        grades = (aorta.severity for aorta in simulated)
        labeled = set()
        for grade, run in groupby(
            zip(grades, pairwise(edges), strict=True), key=itemgetter(0)
        ):
            if grade in hatches:
                spans = [span for _, span in run]
                ax.axvspan(
                    spans[0][0],
                    spans[-1][1],
                    facecolor=("gray", 0.25),
                    hatch=hatches[grade],
                    hatchcolor=("dimgray", 0.5),
                    linewidth=0,
                    label="_" if grade in labeled else grade,
                )
                labeled.add(grade)
        ax.set(xlabel="Age, years", ylabel="Diameter, mm")
        ax.grid(visible=True, alpha=0.3)
        ax.legend(title="Shaded: 90 % normal range")
        return ax
