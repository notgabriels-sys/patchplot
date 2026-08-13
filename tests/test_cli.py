from __future__ import annotations

import json

from patchplot.cli import main

from .helpers import VALID_PLAN, write_plan


def test_check_command_prints_human_and_json_reports(tmp_path, capsys):
    source = write_plan(tmp_path)

    assert main(["check", str(source)]) == 0
    human = capsys.readouterr().out
    assert "OK: declared live rig" in human
    assert "STATUS UNVERIFIED" in human

    assert main(["check", str(source), "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["ok"] is True
    assert report["show"]["artist"] == "Example Performer"
    assert report["inputs"][0]["id"] == "main-left"


def test_check_command_returns_nonzero_for_invalid_plan(tmp_path, capsys):
    source = write_plan(tmp_path, VALID_PLAN.replace("power_outlets = 4", "power_outlets = -4"))

    assert main(["check", str(source)]) == 1
    output = capsys.readouterr().out
    assert "ERROR:" in output
    assert "power_outlets must be a non-negative integer" in output


def test_build_command_creates_packet(tmp_path, capsys):
    source = write_plan(tmp_path)
    output = tmp_path / "packet"

    assert main(["build", str(source), "--output", str(output)]) == 0
    message = capsys.readouterr().out
    assert "Built Patchplot packet" in message
    assert (output / "manifest.json").is_file()
