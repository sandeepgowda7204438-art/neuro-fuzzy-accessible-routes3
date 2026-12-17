"""FastAPI demo API with a small browser dashboard.

Install the optional dashboard dependencies with ``pip install -r requirements.txt``.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from .network import NODES
from .simulator import CampusEngine

app = FastAPI(
    title="Neuro-Fuzzy Accessible Route API",
    description="Synthetic live campus routing demo using an MLP, fuzzy inference, and a genetic algorithm.",
    version="1.0.0",
)
engine = CampusEngine()
TEMPLATE = Path(__file__).parent / "templates" / "index.html"


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard() -> str:
    return TEMPLATE.read_text(encoding="utf-8")


@app.get("/api/v1/health")
def health() -> dict:
    return {"status": "ok", "tick": engine.state().get("tick", 0)}


@app.get("/api/v1/state")
def get_state() -> dict:
    return engine.state()


@app.post("/api/v1/step")
def next_step(start: str = "gate", destination: str = "admin") -> dict:
    if start not in NODES or destination not in NODES:
        raise HTTPException(status_code=400, detail="Unknown node id. See /api/v1/state for available nodes.")
    try:
        return engine.step(start, destination)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
