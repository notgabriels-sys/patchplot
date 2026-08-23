# Patchplot

Patchplot is an offline command-line tool for turning one declared live-rig
layout into a clear static stage plot, FOH input list, and technical notes.
It is useful after the high-level show plan exists and before a production
contact needs a precise artist-side layout.

It complements [Showgrid](https://github.com/notgabriels-sys/showgrid):
Showgrid covers a show-day plan and high-level technical brief; Patchplot
focuses on positioned stations, individual signal paths, phantom-power state,
and printable layout geometry.

Every generated document makes its boundary explicit:

```text
DECLARED LIVE RIG PLAN - VENUE, POWER, I/O, MONITORING, AND SOUNDCHECK STATUS UNVERIFIED
```

The tool does not contact a venue, scrape rider requirements, inspect the
space, confirm gear or infrastructure, send a file, publish a rider, book a
show, or treat a previous setup as current fact.

## Install

Requires Python 3.11 or later.

```bash
uv tool install .
```

For a development checkout:

```bash
uv venv
uv pip install --python .venv/bin/python -e '.[dev]'
```

## Use

Start from the fictional example. Replace all names, equipment descriptions,
and dimensions with the current, independently checked plan for the specific
performance.

```bash
cp examples/patchplot-example.toml my-live-rig.toml
patchplot check my-live-rig.toml
patchplot build my-live-rig.toml --output ./live-rig-packet
```

For scripts or inspection:

```bash
patchplot check my-live-rig.toml --json
```

`build` refuses to overwrite an existing directory. Reconfirm every detail
with the venue or production contact before sharing or relying on the output.

## Input shape

`y_m` is measured from the audience/front edge back toward the rear of the
stage. `x_m` is measured from stage left. Station rectangles must fit inside
the declared stage and may touch but cannot overlap.

```toml
[show]
artist = "Artist name"
title = "Set title or configuration"
format = "Live electronic performance"

[stage]
width_m = 6.0
depth_m = 4.0

[requirements]
monitoring = "Declared monitoring requirement"
power = "Declared power requirement"
soundcheck_minutes = 45

[[stations]]
id = "main-live-table"
label = "Main live table"
x_m = 2.0
y_m = 0.8
width_m = 2.0
depth_m = 0.8
power_outlets = 4
notes = "Optional artist-side note"

[[inputs]]
id = "main-left"
station = "main-live-table"
source = "Main mixer left"
connector = "XLR male"
destination = "FOH"
phantom_power = "off" # off or not-applicable
notes = "Optional artist-side note"
```

Input IDs and station IDs are lowercase kebab-case. Each input must name a
declared station and a phantom-power state. At least one `FOH` destination is
required. Patchplot enforces a non-negative power-outlet count per station,
but it does not establish electrical capacity or distribution on site.

## Generated packet

```text
live-rig-packet/
├── STAGE_PLOT.svg
├── INPUT_LIST.csv
├── PATCH_NOTES.md
└── manifest.json
```

`STAGE_PLOT.svg` is self-contained, contains no scripts, external assets,
CSS imports, hyperlinks, or URLs beyond the required SVG namespace, and
escapes all declared text. `manifest.json` records hashes for generated files,
not venue or performance evidence.

## Safety boundary

- The TOML is an artist-side declaration, not a venue-accepted rider.
- Check recipient, dimensions, layout, access, local mains supply, output
  connectors, phantom-power handling, DI requirements, monitoring, crew,
  cabling, and soundcheck time with the current production contact.
- This operational validation is not legal, electrical, or safety advice.
- Example data is entirely fictional and should not be represented as a real
  artist’s current configuration.

## Development

```bash
uv run pytest
uv build
```

The suite uses only fictional example data and does not communicate with any
external system.

## Licence

[MIT](LICENSE)

---

---

<!-- funnel-footer -->
Part of the Gabriel Tools + Code catalog — [browse all tools, products, repositories, and services](https://gabriel-tools-and-code.notgabriels960914.chatgpt.site/).

Free and open source: [theme-contrast](https://github.com/notgabriels-sys/theme-contrast) (WCAG contrast checking for colour themes) · [htmlshot](https://github.com/notgabriels-sys/htmlshot) (HTML → exact-size PNG/PDF) · [50 dark themes for Claude Code](https://github.com/notgabriels-sys/claude-code-50-dark-themes).

Hologram People soundware and Gabriel audio/product work are linked from the master catalog above.

Mixing and mastering enquiries — [public preview](https://gabriel-mixing-and-mastering-d1dmyt.v2.appdeploy.ai/).
