from __future__ import annotations

import csv
import json
from xml.etree import ElementTree

import pytest

from patchplot.build import BuildError, build_patchplot

from .helpers import VALID_PLAN, write_plan


def test_build_creates_static_printable_plot_and_input_list(tmp_path):
    source = write_plan(tmp_path, VALID_PLAN.replace("Example Performer", "Example <&> Performer"))
    output = tmp_path / "patch-packet"

    result = build_patchplot(source, output)

    assert result.output_dir == output
    assert (output / "STAGE_PLOT.svg").is_file()
    assert (output / "INPUT_LIST.csv").is_file()
    assert (output / "PATCH_NOTES.md").is_file()
    svg = (output / "STAGE_PLOT.svg").read_text(encoding="utf-8")
    assert "Example &lt;&amp;&gt; Performer" in svg
    assert "<script" not in svg.lower()
    assert "href=" not in svg.lower()
    assert "url(" not in svg.lower()
    assert ElementTree.fromstring(svg).tag.endswith("svg")

    with (output / "INPUT_LIST.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0] == {
        "id": "main-left",
        "station": "main-live-table",
        "source": "Main mixer left",
        "connector": "XLR male",
        "destination": "FOH",
        "phantom_power": "off",
        "notes": "Artist-side output; FOH patch remains unverified.",
    }

    notes = (output / "PATCH_NOTES.md").read_text(encoding="utf-8")
    assert "DECLARED LIVE RIG PLAN" in notes
    assert "does not confirm venue acceptance, space, power, I/O, monitoring, crew, or soundcheck" in notes

    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["format"] == "patchplot-manifest/v1"
    assert manifest["station_count"] == 2
    assert [entry["path"] for entry in manifest["files"]] == [
        "INPUT_LIST.csv",
        "PATCH_NOTES.md",
        "STAGE_PLOT.svg",
    ]


def test_build_does_not_write_when_plan_is_invalid(tmp_path):
    source = write_plan(tmp_path, VALID_PLAN.replace('phantom_power = "off"', 'phantom_power = "on"'))
    output = tmp_path / "patch-packet"

    with pytest.raises(BuildError, match="phantom_power"):
        build_patchplot(source, output)

    assert not output.exists()


def test_build_refuses_to_overwrite_existing_output(tmp_path):
    source = write_plan(tmp_path)
    output = tmp_path / "patch-packet"
    output.mkdir()
    (output / "keep.txt").write_text("keep", encoding="utf-8")

    with pytest.raises(BuildError, match="already exists"):
        build_patchplot(source, output)

    assert (output / "keep.txt").read_text(encoding="utf-8") == "keep"
