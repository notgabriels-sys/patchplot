from __future__ import annotations

import math
import re
from typing import Any

from .models import PHANTOM_POWER_STATES, InputChannel, PatchPlan, Station


_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def validate_plan(plan: PatchPlan) -> list[str]:
    """Return every internal-consistency issue in a declared live-rig plan."""

    errors = list(plan.structure_errors)
    _validate_show(plan, errors)
    stage_is_valid = _validate_stage(plan, errors)
    _validate_requirements(plan, errors)

    if not plan.stations:
        errors.append("at least one stations entry is required")

    seen_station_ids: dict[str, int] = {}
    valid_rectangles: list[Station] = []
    for index, station in enumerate(plan.stations):
        prefix = _station_prefix(index, station)
        station_geometry_is_valid = _validate_station(station, prefix, errors)
        if station_geometry_is_valid:
            valid_rectangles.append(station)
            if stage_is_valid:
                _validate_station_bounds(plan, station, prefix, errors)

        if _is_nonempty_string(station.id):
            existing = seen_station_ids.get(station.id)
            if existing is not None:
                errors.append(f"{prefix}.id duplicates station {existing + 1}")
            else:
                seen_station_ids[station.id] = index

    for index, station in enumerate(valid_rectangles):
        for other in valid_rectangles[index + 1 :]:
            if _rectangles_overlap(station, other):
                errors.append(
                    f"{_station_prefix_for_value(station)} overlaps station "
                    f"{_station_prefix_for_value(other)}"
                )

    _validate_inputs(plan, seen_station_ids, errors)
    return errors


def _validate_show(plan: PatchPlan, errors: list[str]) -> None:
    for field in ("artist", "title", "format"):
        if not _is_nonempty_string(getattr(plan.show, field)):
            errors.append(f"show.{field} is required")


def _validate_stage(plan: PatchPlan, errors: list[str]) -> bool:
    is_valid = True
    for field in ("width_m", "depth_m"):
        if not _is_positive_finite_number(getattr(plan.stage, field)):
            errors.append(f"stage.{field} must be a positive finite number")
            is_valid = False
    return is_valid


def _validate_requirements(plan: PatchPlan, errors: list[str]) -> None:
    for field in ("monitoring", "power"):
        if not _is_nonempty_string(getattr(plan.requirements, field)):
            errors.append(f"requirements.{field} is required")
    if not _is_positive_integer(plan.requirements.soundcheck_minutes):
        errors.append("requirements.soundcheck_minutes must be a positive integer")


def _validate_station(station: Station, prefix: str, errors: list[str]) -> bool:
    for field in ("id", "label"):
        if not _is_nonempty_string(getattr(station, field)):
            errors.append(f"{prefix}.{field} is required")
    if _is_nonempty_string(station.id) and not _ID_PATTERN.fullmatch(station.id):
        errors.append(f"{prefix}.id must be lowercase kebab-case")

    coordinate_valid = True
    for field in ("x_m", "y_m"):
        if not _is_nonnegative_finite_number(getattr(station, field)):
            errors.append(f"{prefix}.{field} must be a non-negative finite number")
            coordinate_valid = False
    dimensions_valid = True
    for field in ("width_m", "depth_m"):
        if not _is_positive_finite_number(getattr(station, field)):
            errors.append(f"{prefix}.{field} must be a positive finite number")
            dimensions_valid = False
    if not _is_nonnegative_integer(station.power_outlets):
        errors.append(f"{prefix}.power_outlets must be a non-negative integer")
    if station.notes is not None and not isinstance(station.notes, str):
        errors.append(f"{prefix}.notes must be text when supplied")
    return coordinate_valid and dimensions_valid


def _validate_station_bounds(plan: PatchPlan, station: Station, prefix: str, errors: list[str]) -> None:
    if float(station.x_m) + float(station.width_m) > float(plan.stage.width_m):
        errors.append(f"{prefix}.x_m + width_m exceeds stage.width_m")
    if float(station.y_m) + float(station.depth_m) > float(plan.stage.depth_m):
        errors.append(f"{prefix}.y_m + depth_m exceeds stage.depth_m")


def _validate_inputs(plan: PatchPlan, station_ids: dict[str, int], errors: list[str]) -> None:
    if not plan.inputs:
        errors.append("at least one inputs entry is required")

    seen_input_ids: dict[str, int] = {}
    has_foh_destination = False
    for index, item in enumerate(plan.inputs):
        prefix = _input_prefix(index, item)
        for field in ("id", "station", "source", "connector", "destination", "phantom_power"):
            if not _is_nonempty_string(getattr(item, field)):
                errors.append(f"{prefix}.{field} is required")
        if _is_nonempty_string(item.id) and not _ID_PATTERN.fullmatch(item.id):
            errors.append(f"{prefix}.id must be lowercase kebab-case")
        if _is_nonempty_string(item.id):
            existing = seen_input_ids.get(item.id)
            if existing is not None:
                errors.append(f"{prefix}.id duplicates input {existing + 1}")
            else:
                seen_input_ids[item.id] = index
        if _is_nonempty_string(item.station) and item.station not in station_ids:
            errors.append(f"{prefix}.station references unknown station {item.station}")
        if item.phantom_power not in PHANTOM_POWER_STATES:
            errors.append(f"{prefix}.phantom_power must be off or not-applicable")
        if item.notes is not None and not isinstance(item.notes, str):
            errors.append(f"{prefix}.notes must be text when supplied")
        if item.destination == "FOH":
            has_foh_destination = True

    if plan.inputs and not has_foh_destination:
        errors.append("at least one input with destination FOH is required")


def _rectangles_overlap(first: Station, second: Station) -> bool:
    return (
        float(first.x_m) < float(second.x_m) + float(second.width_m)
        and float(first.x_m) + float(first.width_m) > float(second.x_m)
        and float(first.y_m) < float(second.y_m) + float(second.depth_m)
        and float(first.y_m) + float(first.depth_m) > float(second.y_m)
    )


def _station_prefix(index: int, station: Station) -> str:
    return _station_prefix_for_value(station) if _is_nonempty_string(station.id) else f"stations[{index}]"


def _station_prefix_for_value(station: Station) -> str:
    return str(station.id)


def _input_prefix(index: int, item: InputChannel) -> str:
    return str(item.id) if _is_nonempty_string(item.id) else f"inputs[{index}]"


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _is_positive_finite_number(value: Any) -> bool:
    return _is_finite_number(value) and float(value) > 0


def _is_nonnegative_finite_number(value: Any) -> bool:
    return _is_finite_number(value) and float(value) >= 0


def _is_positive_integer(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _is_nonnegative_integer(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0
