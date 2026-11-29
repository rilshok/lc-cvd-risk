"""Dataset: analyses of every person, keyed by identifier."""

from __future__ import annotations

from importlib import import_module
from typing import TYPE_CHECKING, Any, Self, TypedDict

from lc_cvd_risk.data.analysis import Analysis

if TYPE_CHECKING:
    from collections.abc import Iterable


class EntryJson(TypedDict):
    """Serialized analysis: its class path and fields."""

    factory: str
    kwargs: dict[str, Any]


class Dataset:
    """Analyses of every person, keyed by identifier."""

    def __init__(self, data: dict[str, set[Analysis]] | None = None) -> None:
        """Create a dataset from `data`, empty if `None`."""
        self.data: dict[str, set[Analysis]] = {} if data is None else data

    def add(self, uid: str, entry: Analysis | Iterable[Analysis]) -> None:
        """Add one or several analyses of `uid`."""
        if not isinstance(entry, Analysis):
            for e in entry:
                self.add(uid, e)
            return
        self.data.setdefault(uid, set()).add(entry)

    def __getitem__(self, uid: str) -> set[Analysis]:
        """Analyses of `uid`, `KeyError` if absent."""
        history = self.data.get(uid)
        if history is None:
            msg = f"no history for {uid!r}"
            raise KeyError(msg)
        return history

    def pop(self, uid: str) -> set[Analysis]:
        """Remove and return the analyses of `uid`, `KeyError` if absent."""
        history = self.data.pop(uid, None)
        if history is None:
            msg = f"no history for {uid!r}"
            raise KeyError(msg)
        return history

    def dump(self) -> dict[str, list[EntryJson]]:
        """Serialize to JSON-compatible data, analyses sorted by time."""
        return {
            identifier: [
                {
                    "factory": f"{type(entry).__module__}:{type(entry).__name__}",
                    "kwargs": entry.model_dump(mode="json"),
                }
                for entry in sorted(
                    story,
                    key=lambda e: (e.days_since_birth, type(e).__name__),
                )
            ]
            for identifier, story in self.data.items()
        }

    @classmethod
    def load(cls, data: dict[str, list[EntryJson]]) -> Self:
        """Restore a dataset from the output of `dump`."""
        content: dict[str, set[Analysis]] = {}
        for identifier, history_json in data.items():
            history: set[Analysis] = set()
            for entry_json in history_json:
                module_name, factory_name = entry_json["factory"].split(":")
                factory = getattr(import_module(module_name), factory_name)
                entry = factory(**entry_json["kwargs"])
                history.add(entry)
            content[identifier] = history
        return cls(data=content)

    @property
    def uids(self) -> list[str]:
        """Identifiers of all persons."""
        return list(self.data.keys())
