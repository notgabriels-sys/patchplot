# Patchplot design

**Date:** 2026-08-13
**Status:** Approved implementation plan

## Purpose

Patchplot creates a detailed, local technical handoff from a declared live
electronic-rig plan. It covers the narrow gap between a high-level technical
brief and a venue-ready working layout: placed performance stations, named FOH
inputs, declared phantom-power handling, station-level power counts, and a
printable static SVG stage plot.

It complements, rather than replaces, Showgrid. Showgrid handles the show-day
schedule and high-level artist-side technical brief. Patchplot handles the
physical layout and explicit input list for one configuration.

## Explicit boundaries

- No network calls, venue lookup, rider scraping, email, publishing, booking,
  file sharing, or confirmation workflow.
- It never confirms that a venue accepts the plot, has enough space, power,
  monitoring, I/O, DI boxes, cabling, staffing, or soundcheck time.
- It never infers a current performer’s equipment from a previous rider.
- The input is an artist-side declaration. All venue-facing details must be
  rechecked with the current production contact before use.
- Example data is fictional and must not be mistaken for a current rider.

## CLI

```text
patchplot check PATCHPLOT_TOML [--json]
patchplot build PATCHPLOT_TOML --output OUTPUT_DIR
```

`check` validates only internal consistency. `build` first checks and then
atomically creates a new output directory; it will not overwrite existing
output.

## Input model

```toml
[show]
artist = "..."
title = "..."
format = "Live electronic performance"

[stage]
width_m = 6.0
depth_m = 4.0

[requirements]
monitoring = "..."
power = "..."
soundcheck_minutes = 45

[[stations]]
id = "main-live-table"
label = "Main live table"
x_m = 2.0             # left edge, measured from stage left
y_m = 0.8             # front edge, measured back from the audience edge
width_m = 2.0
depth_m = 0.8
power_outlets = 4
notes = "..."         # optional

[[inputs]]
id = "main-left"
station = "main-live-table"
source = "Main mixer left"
connector = "XLR male"
destination = "FOH"
phantom_power = "off" # off or not-applicable
notes = "..."         # optional
```

The plot places the audience along the bottom of the image. `x_m` is measured
from stage left. `y_m` is measured from the audience/front edge towards the
back of the stage. Each station rectangle must remain completely inside the
declared stage dimensions and must not overlap another station.

## Validation rules

- Required show, requirements, station, and input labels are non-empty.
- Stage and station dimensions are positive finite values. Positions are
  non-negative and every station must fit entirely within the stage.
- Station and input ids are unique lowercase kebab-case values.
- Station rectangles may touch but cannot overlap.
- Station power outlet count is a non-negative integer; soundcheck minutes are
  a positive integer.
- Each input points to a declared station and specifies a source, connector,
  destination, and explicit `phantom_power` state (`off` or `not-applicable`).
- At least one input whose declared destination is `FOH` is required.
- The source contains no network, browser, subprocess, or venue-contact code.

## Outputs

```text
STAGE_PLOT.svg
INPUT_LIST.csv
PATCH_NOTES.md
manifest.json
```

All human-readable outputs begin with:

```text
DECLARED LIVE RIG PLAN - VENUE, POWER, I/O, MONITORING, AND SOUNDCHECK STATUS UNVERIFIED
```

The SVG is self-contained: it contains only basic static SVG elements and
escaped user text. It references no external files, CSS, fonts, scripts, or
URLs. The manifest hashes the generated files, not the real venue system.

## Test plan

- valid TOML parsing and missing/malformed-file errors;
- dimensions, bounds, overlap, identifiers, power count, input-reference,
  phantom-power, and FOH-input checks;
- human and JSON command reports;
- deterministic SVG, CSV, Markdown, and manifest construction;
- SVG text escaping and absence of scripts/external URLs;
- no output for invalid input and no overwrite of existing data;
- installed command and source/wheel package smoke checks before publishing.
