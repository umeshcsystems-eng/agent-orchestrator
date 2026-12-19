"""Acceptance tests for route_after_reflect (STEP-01). Do not edit; make them pass."""
import pytest

from orchestrator.routing import MAX_ITERATIONS, MAX_REPLANS, route_after_reflect


def state(verdict, iterations=1, replans=0):
    return {"reflection": {"verdict": verdict, "reason": "test"},
            "iterations": iterations, "replans": replans}


def test_continue_goes_to_act():
    assert route_after_reflect(state("continue")) == "act"


def test_done_goes_to_finish():
    assert route_after_reflect(state("done")) == "finish"


def test_replan_goes_to_plan_while_budget_left():
    assert route_after_reflect(state("replan", replans=0)) == "plan"


def test_replan_budget_exhausted_goes_to_finish():
    assert route_after_reflect(state("replan", replans=MAX_REPLANS)) == "finish"


@pytest.mark.parametrize("verdict", ["continue", "replan", "done"])
def test_safety_stop_beats_every_verdict(verdict):
    assert route_after_reflect(state(verdict, iterations=MAX_ITERATIONS)) == "finish"


def test_limits_are_sane():
    assert 1 <= MAX_REPLANS < MAX_ITERATIONS <= 20
