# Agent Orchestration System

A plan → act → reflect agent for a custom-machine builder's ERP data, built in four daily steps.

Data is synthetic, for **Ridgeway Automation Co.**, a fictional custom-machine builder modeled on the kind of data a shop like SDC Automation produces. Not affiliated with SDC; no real company data.

**Stack (by Day 4):** Python · LangGraph · Claude API · Redis · Postgres · FastAPI · Celery

## Quick start (Windows PowerShell)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
python -m orchestrator "Why is J-26041 at risk of shipping late?"
python -m orchestrator --diagram     # Mermaid diagram of the graph
```

## Roadmap
| Day | Ticket | What ships |
|---|---|---|
| 1 | STEP-01 | Agent graph: state, plan/act/reflect/finish nodes, routing, tests |
| 2 | STEP-02 | Tool registry with typed (Pydantic) input schemas over Postgres; Claude drives plan + reflect |
| 3 | STEP-03, STEP-04 | Redis memory between steps; human approval checkpoint for high-risk actions |
| 4 | STEP-05 + service | Step-by-step run log with replay; FastAPI endpoint + Celery worker; demo |

## Layout
```
orchestrator/   state.py · nodes.py · routing.py · graph.py · fake_tools.py (temporary)
data/fixtures/  ridgeway_sample.json
docs/           tickets/ (work items) · adr/ (design decisions)
tests/          test_routing.py · test_graph.py
```
