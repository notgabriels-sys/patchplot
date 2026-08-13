from __future__ import annotations

from pathlib import Path

import pytest

from patchplot.parser import PlanParseError, load_plan

from .helpers import write_plan


def test_load_plan_parses_declared_stations_and_inputs(tmp_path):
    plan = load_plan(write_plan(tmp_path))

    assert plan.show.artist == "Example Performer"
    assert plan.stage.width_m == 6.0
    assert [station.id for station in plan.stations] == ["main-live-table", "side-control-table"]
    assert [item.id for item in plan.inputs] == ["main-left", "main-right"]
    assert plan.inputs[0].phantom_power == "off"


def test_load_plan_explains_invalid_toml(tmp_path):
    source = write_plan(tmp_path, "[show\nartist = \"Broken\"\n")

    with pytest.raises(PlanParseError, match="could not parse TOML"):
        load_plan(source)


def test_load_plan_explains_missing_file(tmp_path):
    source = Path(tmp_path) / "missing.toml"

    with pytest.raises(PlanParseError, match="does not exist"):
        load_plan(source)
