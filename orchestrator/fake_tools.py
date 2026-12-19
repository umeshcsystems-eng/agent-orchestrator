"""TEMPORARY stand-in tools that read the JSON fixture.

Day 2 (STEP-02) replaces these with real, registered tools that have typed
input schemas and query Postgres. Keeping the same names now means the graph
does not change when the real tools arrive.
"""
from __future__ import annotations

import json
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

FIXTURE = Path(__file__).resolve().parent.parent / "data" / "fixtures" / "ridgeway_sample.json"


class ToolError(Exception):
    """Raised when a tool cannot do what it was asked (e.g. unknown job)."""


@lru_cache(maxsize=1)
def _data() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def get_job(job_id: str) -> dict[str, Any]:
    for job in _data()["jobs"]:
        if job["job_id"] == job_id:
            return job
    raise ToolError(f"job {job_id} not found")


def get_open_pos(job_id: str) -> list[dict[str, Any]]:
    out = []
    for po in _data()["purchase_orders"]:
        if po["job_id"] == job_id and po["status"] == "open":
            days_late = (date.fromisoformat(po["revised_date"])
                         - date.fromisoformat(po["promised_date"])).days
            out.append({**po, "days_late": days_late})
    return out


def get_labor_vs_budget(job_id: str) -> list[dict[str, Any]]:
    rows = [r for r in _data()["labor_by_department"] if r["job_id"] == job_id]
    return [{**r, "variance_hours": r["actual_hours"] - r["budget_hours"]} for r in rows]


def list_open_jobs() -> list[dict[str, Any]]:
    return [{"job_id": j["job_id"], "title": j["title"], "ship_date": j["ship_date"]}
            for j in _data()["jobs"]]


TOOLS = {
    "get_job": get_job,
    "get_open_pos": get_open_pos,
    "get_labor_vs_budget": get_labor_vs_budget,
    "list_open_jobs": list_open_jobs,
}
