from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .models import DECLARED_STATUS, PatchPlan
from .parser import PlanParseError, load_plan
from .validation import validate_plan


@dataclass(frozen=True)
class CheckReport:
    ok: bool
    errors: tuple[str, ...]
    plan: PatchPlan | None
    public_status: str = DECLARED_STATUS

    def as_dict(self) -> dict[str, Any]:
        plan = self.plan
        return {
            "ok": self.ok,
            "errors": list(self.errors),
            "public_status": self.public_status,
            "show": None
            if plan is None
            else {
                "artist": plan.show.artist,
                "title": plan.show.title,
                "format": plan.show.format,
            },
            "stage": None
            if plan is None
            else {"width_m": plan.stage.width_m, "depth_m": plan.stage.depth_m},
            "stations": []
            if plan is None
            else [
                {
                    "id": station.id,
                    "label": station.label,
                    "x_m": station.x_m,
                    "y_m": station.y_m,
                    "power_outlets": station.power_outlets,
                }
                for station in plan.stations
            ],
            "inputs": []
            if plan is None
            else [
                {
                    "id": item.id,
                    "station": item.station,
                    "destination": item.destination,
                    "phantom_power": item.phantom_power,
                }
                for item in plan.inputs
            ],
        }


def check_plan(source: str | Path) -> CheckReport:
    """Validate a local artist-side plan without contacting external systems."""

    try:
        plan = load_plan(source)
    except PlanParseError as error:
        return CheckReport(ok=False, errors=(str(error),), plan=None)

    errors = tuple(validate_plan(plan))
    return CheckReport(ok=not errors, errors=errors, plan=plan)
