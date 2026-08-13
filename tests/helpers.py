from __future__ import annotations

from pathlib import Path


VALID_PLAN = '''
[show]
artist = "Example Performer"
title = "Fictional Electronic Live Set"
format = "Live electronic performance"

[stage]
width_m = 6.0
depth_m = 4.0

[requirements]
monitoring = "One declared stereo monitor mix at the main live table."
power = "Declared local power at each station; venue capacity is unverified."
soundcheck_minutes = 45

[[stations]]
id = "main-live-table"
label = "Main live table"
x_m = 2.0
y_m = 0.6
width_m = 2.0
depth_m = 0.8
power_outlets = 4
notes = "Primary performance position."

[[stations]]
id = "side-control-table"
label = "Side control table"
x_m = 4.6
y_m = 1.6
width_m = 1.0
depth_m = 0.6
power_outlets = 2

[[inputs]]
id = "main-left"
station = "main-live-table"
source = "Main mixer left"
connector = "XLR male"
destination = "FOH"
phantom_power = "off"
notes = "Artist-side output; FOH patch remains unverified."

[[inputs]]
id = "main-right"
station = "main-live-table"
source = "Main mixer right"
connector = "XLR male"
destination = "FOH"
phantom_power = "off"
'''.lstrip()


def write_plan(tmp_path: Path, content: str = VALID_PLAN) -> Path:
    path = tmp_path / "patchplot.toml"
    path.write_text(content, encoding="utf-8")
    return path
