from __future__ import annotations

import csv
from html import escape
from io import StringIO
import math

from .models import DECLARED_STATUS, InputChannel, PatchPlan, Station


_DISCLAIMER = (
    "This is an artist-side declared plan. It does not confirm venue acceptance, space, power, "
    "I/O, monitoring, crew, or soundcheck. Reconfirm every detail with the current production "
    "contact before sharing or relying on it."
)


def render_stage_plot(plan: PatchPlan) -> str:
    """Render a self-contained static SVG with only escaped user text."""

    outer_width = 1200
    margin_left = 100
    margin_right = 100
    margin_top = 132
    audience_height = 52
    footer_height = 70
    available_width = outer_width - margin_left - margin_right
    available_height = 600
    scale = min(available_width / float(plan.stage.width_m), available_height / float(plan.stage.depth_m))
    stage_width = float(plan.stage.width_m) * scale
    stage_height = float(plan.stage.depth_m) * scale
    stage_left = (outer_width - stage_width) / 2
    stage_top = margin_top
    stage_front = stage_top + stage_height
    outer_height = math.ceil(stage_front + audience_height + footer_height)

    title = f"{_svg_text(plan.show.artist)} - {_svg_text(plan.show.title)}"
    aria_label = _svg_attr(f"Static stage plot for {plan.show.artist}: {plan.show.title}")
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{outer_width}" height="{outer_height}" '
            f'viewBox="0 0 {outer_width} {outer_height}" role="img" aria-label="{aria_label}">'
        ),
        f'  <rect x="0" y="0" width="{outer_width}" height="{outer_height}" fill="#11110F"/>',
        f'  <text x="{outer_width / 2:.2f}" y="48" text-anchor="middle" fill="#E9E4D8" '
        'font-family="Helvetica, Arial, sans-serif" font-size="28" font-weight="700">'
        f"{title}</text>",
        f'  <text x="{outer_width / 2:.2f}" y="78" text-anchor="middle" fill="#A7875B" '
        'font-family="Helvetica, Arial, sans-serif" font-size="15">'
        f"DECLARED PLOT · {float(plan.stage.width_m):g} m W × {float(plan.stage.depth_m):g} m D · NOT VENUE CONFIRMED</text>",
        f'  <rect x="{stage_left:.2f}" y="{stage_top:.2f}" width="{stage_width:.2f}" '
        f'height="{stage_height:.2f}" fill="#24231F" stroke="#A7875B" stroke-width="2"/>',
        f'  <text x="{stage_left + 12:.2f}" y="{stage_top + 25:.2f}" fill="#A7875B" '
        'font-family="Helvetica, Arial, sans-serif" font-size="13">STAGE REAR</text>',
    ]

    for station in plan.stations:
        lines.extend(_render_station(station, stage_left, stage_top, stage_height, scale))

    lines.extend(
        [
            f'  <rect x="{stage_left:.2f}" y="{stage_front:.2f}" width="{stage_width:.2f}" '
            f'height="{audience_height}" fill="#A7875B"/>',
            f'  <text x="{outer_width / 2:.2f}" y="{stage_front + 32:.2f}" text-anchor="middle" '
            'fill="#11110F" font-family="Helvetica, Arial, sans-serif" font-size="16" font-weight="700">'
            "AUDIENCE / STAGE FRONT</text>",
            f'  <text x="{outer_width / 2:.2f}" y="{outer_height - 28}" text-anchor="middle" '
            'fill="#E9E4D8" font-family="Helvetica, Arial, sans-serif" font-size="12">'
            f"{_svg_text(DECLARED_STATUS)}</text>",
            "</svg>",
        ]
    )
    return "\n".join(lines) + "\n"


def render_input_list_csv(plan: PatchPlan) -> str:
    fieldnames = ["id", "station", "source", "connector", "destination", "phantom_power", "notes"]
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for item in plan.inputs:
        writer.writerow(
            {
                "id": _text(item.id),
                "station": _text(item.station),
                "source": _text(item.source),
                "connector": _text(item.connector),
                "destination": _text(item.destination),
                "phantom_power": _text(item.phantom_power),
                "notes": _text(item.notes),
            }
        )
    return output.getvalue()


def render_patch_notes(plan: PatchPlan) -> str:
    lines = [
        f"# Patch notes: {_markdown_text(plan.show.artist)} - {_markdown_text(plan.show.title)}",
        "",
        f"**{DECLARED_STATUS}**",
        "",
        _DISCLAIMER,
        "",
        "## Declared performance",
        "",
        f"- **Format:** {_markdown_text(plan.show.format)}",
        f"- **Stage envelope:** {float(plan.stage.width_m):g} m wide × {float(plan.stage.depth_m):g} m deep",
        f"- **Declared soundcheck:** {_markdown_text(plan.requirements.soundcheck_minutes)} minutes",
        "",
        "## Declared requirements to reconfirm",
        "",
        f"- **Monitoring:** {_markdown_text(plan.requirements.monitoring)}",
        f"- **Power:** {_markdown_text(plan.requirements.power)}",
        "",
        "## Station layout",
        "",
        "| Station | Position from stage left/front | Footprint | Declared outlets | Notes |",
        "| --- | --- | --- | ---: | --- |",
    ]
    for station in plan.stations:
        lines.append(
            "| "
            f"{_markdown_cell(station.label)} | "
            f"{float(station.x_m):g} m / {float(station.y_m):g} m | "
            f"{float(station.width_m):g} m × {float(station.depth_m):g} m | "
            f"{_markdown_text(station.power_outlets)} | "
            f"{_markdown_cell(station.notes)} |"
        )

    lines.extend(
        [
            "",
            "## Declared input routes",
            "",
            "| ID | Station | Source | Connector | Destination | Phantom power |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for item in plan.inputs:
        lines.append(
            "| "
            f"{_markdown_cell(item.id)} | {_markdown_cell(item.station)} | {_markdown_cell(item.source)} | "
            f"{_markdown_cell(item.connector)} | {_markdown_cell(item.destination)} | "
            f"{_markdown_cell(item.phantom_power)} |"
        )

    lines.extend(
        [
            "",
            "## Manual confirmation before use",
            "",
            "- [ ] Venue or production contact confirmed the exact current stage dimensions and access route.",
            "- [ ] Venue or production contact confirmed each input, connector, DI need, and phantom-power handling.",
            "- [ ] Venue or production contact confirmed local power distribution, monitoring, crew, cabling, and soundcheck.",
            "- [ ] The performer rechecked this rig against the current configuration, not a previous rider.",
            "- [ ] Any shared file is marked as an artist-side plan until the venue confirms it in writing.",
            "",
        ]
    )
    return "\n".join(lines)


def _render_station(
    station: Station,
    stage_left: float,
    stage_top: float,
    stage_height: float,
    scale: float,
) -> list[str]:
    x = stage_left + float(station.x_m) * scale
    y = stage_top + stage_height - (float(station.y_m) + float(station.depth_m)) * scale
    width = float(station.width_m) * scale
    height = float(station.depth_m) * scale
    text_x = x + min(14, width / 8)
    label_y = y + min(27, height * 0.38)
    detail_y = y + min(49, height * 0.7)
    return [
        f'  <rect x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}" '
        'rx="5" fill="#E9E4D8" stroke="#A7875B" stroke-width="2"/>',
        f'  <text x="{text_x:.2f}" y="{label_y:.2f}" fill="#11110F" '
        'font-family="Helvetica, Arial, sans-serif" font-size="16" font-weight="700">'
        f"{_svg_text(station.label)}</text>",
        f'  <text x="{text_x:.2f}" y="{detail_y:.2f}" fill="#403C34" '
        'font-family="Helvetica, Arial, sans-serif" font-size="12">'
        f"{_svg_text(f'{station.power_outlets} declared outlets')}</text>",
    ]


def _svg_text(value: object) -> str:
    return escape(_text(value).replace("\n", " / "), quote=False)


def _svg_attr(value: object) -> str:
    return escape(_text(value).replace("\n", " / "), quote=True)


def _markdown_text(value: object) -> str:
    return _text(value).replace("\n", " ")


def _markdown_cell(value: object) -> str:
    return _markdown_text(value).replace("|", "\\|")


def _text(value: object) -> str:
    if value is None:
        return ""
    return str(value).replace("\r\n", "\n").replace("\r", "\n")
