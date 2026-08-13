from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


DECLARED_STATUS = (
    "DECLARED LIVE RIG PLAN - VENUE, POWER, I/O, MONITORING, AND SOUNDCHECK STATUS UNVERIFIED"
)
PHANTOM_POWER_STATES = frozenset({"off", "not-applicable"})


@dataclass(frozen=True)
class Show:
    artist: Any = None
    title: Any = None
    format: Any = None


@dataclass(frozen=True)
class Stage:
    width_m: Any = None
    depth_m: Any = None


@dataclass(frozen=True)
class Requirements:
    monitoring: Any = None
    power: Any = None
    soundcheck_minutes: Any = None


@dataclass(frozen=True)
class Station:
    id: Any = None
    label: Any = None
    x_m: Any = None
    y_m: Any = None
    width_m: Any = None
    depth_m: Any = None
    power_outlets: Any = None
    notes: Any = None


@dataclass(frozen=True)
class InputChannel:
    id: Any = None
    station: Any = None
    source: Any = None
    connector: Any = None
    destination: Any = None
    phantom_power: Any = None
    notes: Any = None


@dataclass(frozen=True)
class PatchPlan:
    source: Path
    show: Show
    stage: Stage
    requirements: Requirements
    stations: tuple[Station, ...]
    inputs: tuple[InputChannel, ...]
    structure_errors: tuple[str, ...] = field(default_factory=tuple)
