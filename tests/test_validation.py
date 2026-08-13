from __future__ import annotations

from patchplot.check import check_plan

from .helpers import VALID_PLAN, write_plan


def error_text(path) -> str:
    return "\n".join(check_plan(path).errors)


def test_check_accepts_consistent_declared_live_rig(tmp_path):
    report = check_plan(write_plan(tmp_path))

    assert report.ok
    assert report.plan is not None
    assert report.public_status == (
        "DECLARED LIVE RIG PLAN - VENUE, POWER, I/O, MONITORING, AND SOUNDCHECK STATUS UNVERIFIED"
    )


def test_check_rejects_station_outside_declared_stage(tmp_path):
    content = VALID_PLAN.replace("x_m = 4.6", "x_m = 5.5")

    assert "side-control-table.x_m + width_m exceeds stage.width_m" in error_text(
        write_plan(tmp_path, content)
    )


def test_check_rejects_overlapping_station_rectangles(tmp_path):
    content = VALID_PLAN.replace("x_m = 4.6", "x_m = 3.5").replace("y_m = 1.6", "y_m = 0.8")

    assert "main-live-table overlaps station side-control-table" in error_text(write_plan(tmp_path, content))


def test_check_rejects_bad_station_power_and_ids(tmp_path):
    content = (
        VALID_PLAN.replace('id = "main-live-table"', 'id = "Main Live"')
        .replace("power_outlets = 4", "power_outlets = -1")
    )
    errors = error_text(write_plan(tmp_path, content))

    assert "Main Live.id must be lowercase kebab-case" in errors
    assert "Main Live.power_outlets must be a non-negative integer" in errors


def test_check_requires_declared_input_route_phantom_state_and_foh(tmp_path):
    content = (
        VALID_PLAN.replace('station = "main-live-table"', 'station = "unknown-table"', 1)
        .replace('destination = "FOH"', 'destination = "Monitor"')
        .replace('phantom_power = "off"', 'phantom_power = "on"', 1)
    )
    errors = error_text(write_plan(tmp_path, content))

    assert "main-left.station references unknown station unknown-table" in errors
    assert "main-left.phantom_power must be off or not-applicable" in errors
    assert "at least one input with destination FOH is required" in errors


def test_check_requires_positive_stage_and_soundcheck_values(tmp_path):
    content = (
        VALID_PLAN.replace("width_m = 6.0", "width_m = 0")
        .replace("soundcheck_minutes = 45", "soundcheck_minutes = 0")
    )
    errors = error_text(write_plan(tmp_path, content))

    assert "stage.width_m must be a positive finite number" in errors
    assert "requirements.soundcheck_minutes must be a positive integer" in errors
