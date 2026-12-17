"""Synthetic live-sensor simulator and decision pipeline."""

from __future__ import annotations

import random
import time
from dataclasses import dataclass

from .fuzzy import accessibility_risk, risk_label
from .network import EDGES, NODES, path_name
from .neural import BlockageNetwork, feature_vector
from .optimizer import EdgeCost, GeneticRouteOptimizer


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


@dataclass
class Reading:
    crowd: float
    obstruction: float
    updated_at: float


class CampusEngine:
    """Maintains live readings and recomputes route advice after each sensor tick."""

    def __init__(self, seed: int = 17) -> None:
        self.seed = seed
        self.rng = random.Random(seed)
        self.network = BlockageNetwork(seed=seed)
        self.optimizer = GeneticRouteOptimizer(seed=seed)
        now = time.time()
        self.readings = {
            edge.edge_id: Reading(
                crowd=self.rng.uniform(0.12, 0.45),
                obstruction=self.rng.uniform(0.0, 0.08),
                updated_at=now,
            )
            for edge in EDGES
        }
        self.tick_count = 0
        self.last_state: dict = {}
        self.step()

    def step(self, start: str = "gate", destination: str = "admin") -> dict:
        self.tick_count += 1
        now = time.time()
        for reading in self.readings.values():
            reading.crowd = _clamp(reading.crowd + self.rng.uniform(-0.12, 0.12))
            reading.obstruction = max(0.0, reading.obstruction - 0.16)

        event = None
        # Inject a temporary access issue every 7th tick and occasional crowd spikes.
        if self.tick_count % 7 == 0:
            edge = self.rng.choice(EDGES)
            self.readings[edge.edge_id].obstruction = self.rng.uniform(0.72, 0.96)
            event = f"Temporary obstruction reported on {edge.edge_id}"
        elif self.tick_count % 5 == 0:
            edge = self.rng.choice(EDGES)
            self.readings[edge.edge_id].crowd = max(self.readings[edge.edge_id].crowd, self.rng.uniform(0.72, 0.92))
            event = f"Crowd level increased on {edge.edge_id}"

        edge_states = []
        costs: dict[str, EdgeCost] = {}
        for edge in EDGES:
            reading = self.readings[edge.edge_id]
            reading.updated_at = now
            features = feature_vector(reading.crowd, reading.obstruction, edge.slope_pct, edge.roughness)
            forecast = self.network.predict(features)
            risk = accessibility_risk(edge.slope_pct, reading.crowd, reading.obstruction, forecast)
            costs[edge.edge_id] = EdgeCost(risk, forecast, reading.crowd, reading.obstruction)
            edge_states.append({
                "edge_id": edge.edge_id,
                "from": edge.start,
                "to": edge.end,
                "from_name": NODES[edge.start].name,
                "to_name": NODES[edge.end].name,
                "distance_m": edge.distance_m,
                "slope_pct": edge.slope_pct,
                "roughness": edge.roughness,
                "crowd": round(reading.crowd, 3),
                "obstruction": round(reading.obstruction, 3),
                "forecast_blockage": round(forecast, 3),
                "risk": round(risk, 3),
                "risk_label": risk_label(risk),
                "step_free": edge.step_free,
            })

        routes = self.optimizer.optimize(start, destination, costs)
        self.last_state = {
            "tick": self.tick_count,
            "timestamp": now,
            "source": start,
            "destination": destination,
            "source_name": NODES[start].name,
            "destination_name": NODES[destination].name,
            "event": event,
            "recommended": self._serialize_route(routes[0]),
            "alternatives": [self._serialize_route(route) for route in routes[1:]],
            "edges": edge_states,
            "nodes": [{"id": node.node_id, "name": node.name} for node in NODES.values()],
            "methods": ["Neural network", "Fuzzy logic", "Genetic algorithm"],
            "data_notice": "Synthetic demonstration readings; not real campus sensor data.",
        }
        return self.last_state

    @staticmethod
    def _serialize_route(route) -> dict:
        return {
            "path": list(route.path),
            "name": path_name(route.path),
            "distance_m": round(route.distance_m, 1),
            "risk": round(route.risk, 3),
            "forecast_blockage": round(route.forecast, 3),
            "objective": round(route.objective, 2),
        }

    def state(self) -> dict:
        return self.last_state
