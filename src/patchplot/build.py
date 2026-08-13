from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from .check import check_plan
from .models import DECLARED_STATUS, PatchPlan
from .render import render_input_list_csv, render_patch_notes, render_stage_plot


class BuildError(ValueError):
    """A static patch-plot packet could not be built safely."""


@dataclass(frozen=True)
class BuildResult:
    output_dir: Path
    files: tuple[Path, ...]


def build_patchplot(source: str | Path, output_dir: str | Path) -> BuildResult:
    """Validate an artist-side plan and atomically create a new packet."""

    report = check_plan(source)
    if not report.ok or report.plan is None:
        raise BuildError("cannot build invalid patch plan:\n" + "\n".join(report.errors))

    output = Path(output_dir)
    if output.exists() or output.is_symlink():
        raise BuildError(f"output path already exists: {output}")
    if not output.name:
        raise BuildError("output path must name a directory")

    parent = output.parent
    parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix=f".{output.name}.tmp-", dir=parent))
    try:
        generated = _write_packet(temporary, report.plan)
        os.replace(temporary, output)
    except Exception:
        shutil.rmtree(temporary, ignore_errors=True)
        raise

    return BuildResult(output_dir=output, files=tuple(output / relative for relative in generated))


def _write_packet(root: Path, plan: PatchPlan) -> tuple[Path, ...]:
    generated = (Path("STAGE_PLOT.svg"), Path("INPUT_LIST.csv"), Path("PATCH_NOTES.md"))
    _write_text(root / "STAGE_PLOT.svg", render_stage_plot(plan))
    _write_text(root / "INPUT_LIST.csv", render_input_list_csv(plan))
    _write_text(root / "PATCH_NOTES.md", render_patch_notes(plan))

    manifest = {
        "format": "patchplot-manifest/v1",
        "source_filename": plan.source.name,
        "public_status": DECLARED_STATUS,
        "show": {"artist": plan.show.artist, "title": plan.show.title, "format": plan.show.format},
        "stage": {"width_m": plan.stage.width_m, "depth_m": plan.stage.depth_m},
        "station_count": len(plan.stations),
        "input_count": len(plan.inputs),
        "files": [
            _file_record(root / relative, relative)
            for relative in sorted(generated, key=lambda item: item.as_posix())
        ],
    }
    _write_text(root / "manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return generated + (Path("manifest.json"),)


def _write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


def _file_record(path: Path, relative: Path) -> dict[str, object]:
    payload = path.read_bytes()
    return {
        "path": relative.as_posix(),
        "byte_size": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }
