"""End-to-end tests of the compiled graph on the Ridgeway fixture."""
import pytest

from orchestrator import fake_tools
from orchestrator.fake_tools import ToolError
from orchestrator.graph import build_graph
from orchestrator.state import initial_state


def run(goal):
    return build_graph().invoke(initial_state(goal))


def test_happy_path_finds_late_servo_po():
    out = run("Why is J-26041 at risk of shipping late?")
    assert out["status"] == "done"
    assert [o["tool"] for o in out["observations"]] == [
        "get_job", "get_open_pos", "get_labor_vs_budget"]
    assert "PO-77012" in out["final_answer"]
    assert "Controls engineering +92 h" in out["final_answer"]
    assert out["replans"] == 0


def test_unknown_job_replans_once_then_lists_jobs():
    out = run("Status of J-99999?")
    assert out["replans"] == 1
    assert out["status"] == "done"
    assert "Open jobs: J-26041, J-26038, J-26045" in out["final_answer"]


def test_no_job_id_lists_jobs_without_replanning():
    out = run("Which jobs are open?")
    assert out["replans"] == 0
    assert [o["tool"] for o in out["observations"]] == ["list_open_jobs"]


@pytest.mark.skip(reason="TODO(you): STEP-01 task 3, remove this line when written")
def test_repeated_failures_escalate(monkeypatch):
    """If every tool keeps failing, the agent must stop and escalate, not loop forever.

    Hint: make list_open_jobs always raise ToolError with
        monkeypatch.setitem(fake_tools.TOOLS, "list_open_jobs", <a function that raises>)
    then run a goal with an unknown job id and assert on:
        status, replans (== MAX_REPLANS) and "ESCALATED" in final_answer.
    """
    ...
