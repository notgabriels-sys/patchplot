from __future__ import annotations

from pathlib import Path
from typing import Any
import tomllib

from .models import InputChannel, PatchPlan, Requirements, Show, Stage, Station


class PlanParseError(ValueError):
    """A source file cannot be read as a Patchplot TOML document."""


def load_plan(source: str | Path) -> PatchPlan:
    """Load declared TOML data without applying live-rig validation rules."""

    path = Path(source)
    if not path.is_file():
        raise PlanParseError(f"source file does not exist or is not a file: {path}")

    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError as error:
        raise PlanParseError(f"source file is not UTF-8: {path}") from error
    except tomllib.TOMLDecodeError as error:
        raise PlanParseError(f"could not parse TOML: {error}") from error

    if not isinstance(raw, dict):
        raise PlanParseError("top level must be a TOML table")

    structure_errors: list[str] = []
    show_data = _table(raw.get("show"), "show", structure_errors)
    stage_data = _table(raw.get("stage"), "stage", structure_errors)
    requirements_data = _table(raw.get("requirements"), "requirements", structure_errors)
    station_data = _array_of_tables(raw.get("stations"), "stations", structure_errors)
    input_data = _array_of_tables(raw.get("inputs"), "inputs", structure_errors)

    return PatchPlan(
        source=path,
        show=Show(
            artist=show_data.get("artist"),
            title=show_data.get("title"),
            format=show_data.get("format"),
        ),
        stage=Stage(width_m=stage_data.get("width_m"), depth_m=stage_data.get("depth_m")),
        requirements=Requirements(
            monitoring=requirements_data.get("monitoring"),
            power=requirements_data.get("power"),
            soundcheck_minutes=requirements_data.get("soundcheck_minutes"),
        ),
        stations=tuple(
            Station(
                id=item.get("id"),
                label=item.get("label"),
                x_m=item.get("x_m"),
                y_m=item.get("y_m"),
                width_m=item.get("width_m"),
                depth_m=item.get("depth_m"),
                power_outlets=item.get("power_outlets"),
                notes=item.get("notes"),
            )
            for item in station_data
        ),
        inputs=tuple(
            InputChannel(
                id=item.get("id"),
                station=item.get("station"),
                source=item.get("source"),
                connector=item.get("connector"),
                destination=item.get("destination"),
                phantom_power=item.get("phantom_power"),
                notes=item.get("notes"),
            )
            for item in input_data
        ),
        structure_errors=tuple(structure_errors),
    )


def _table(value: Any, name: str, errors: list[str]) -> dict[str, Any]:
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    errors.append(f"{name} must be a TOML table")
    return {}


def _array_of_tables(value: Any, name: str, errors: list[str]) -> list[dict[str, Any]]:
    if value is None:
        return []
    if not isinstance(value, list):
        errors.append(f"{name} must be an array of TOML tables")
        return []

    tables: list[dict[str, Any]] = []
    for index, item in enumerate(value):
        if isinstance(item, dict):
            tables.append(item)
        else:
            errors.append(f"{name}[{index}] must be a TOML table")
    return tables
