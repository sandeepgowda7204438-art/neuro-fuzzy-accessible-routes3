"""Genetic algorithm for feasible accessible route selection."""

from __future__ import annotations

import random
from dataclasses import dataclass

from .network import all_simple_paths, edges_for_path


@dataclass(frozen=True)
class EdgeCost:
    risk: float
    forecast: float
    crowd: float
    obstruction: float


@dataclass(frozen=True)
class ScoredRoute:
    path: tuple[str, ...]
    distance_m: float
    risk: float
    forecast: float
    objective: float


class GeneticRouteOptimizer:
    """Evolve path chromosomes using tournament selection, crossover, and mutation."""

    def __init__(self, population_size: int = 32, generations: int = 28, mutation_rate: float = 0.18, seed: int = 41) -> None:
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.seed = seed

    @staticmethod
    def _score(path: tuple[str, ...], costs: dict[str, EdgeCost]) -> ScoredRoute:
        edges = edges_for_path(path)
        distance = sum(edge.distance_m for edge in edges)
        risks = [costs[edge.edge_id].risk for edge in edges]
        forecasts = [costs[edge.edge_id].forecast for edge in edges]
        # A meter costs one unit; risk and predicted blockage carry large user-safety penalties.
        objective = distance + 115.0 * sum(risks) + 75.0 * sum(forecasts)
        return ScoredRoute(path, distance, sum(risks) / max(1, len(risks)), max(forecasts, default=0.0), objective)

    @staticmethod
    def _cross(a: tuple[str, ...], b: tuple[str, ...], valid: set[tuple[str, ...]], rng: random.Random) -> tuple[str, ...]:
        common = [node for node in a[1:-1] if node in b[1:-1]]
        rng.shuffle(common)
        for pivot in common:
            candidate = a[: a.index(pivot) + 1] + b[b.index(pivot) + 1 :]
            if candidate in valid:
                return candidate
            candidate = b[: b.index(pivot) + 1] + a[a.index(pivot) + 1 :]
            if candidate in valid:
                return candidate
        return a if rng.random() < 0.5 else b

    def optimize(self, start: str, destination: str, costs: dict[str, EdgeCost], alternatives: int = 3) -> list[ScoredRoute]:
        paths = all_simple_paths(start, destination)
        valid = set(paths)
        rng = random.Random(self.seed + sum(ord(c) for c in start + destination))
        population = [rng.choice(paths) for _ in range(self.population_size)]
        fitness = lambda path: self._score(path, costs).objective

        for _ in range(self.generations):
            population.sort(key=fitness)
            next_generation = population[: max(2, self.population_size // 8)]
            while len(next_generation) < self.population_size:
                parent_a = min(rng.sample(population, k=min(3, len(population))), key=fitness)
                parent_b = min(rng.sample(population, k=min(3, len(population))), key=fitness)
                child = self._cross(parent_a, parent_b, valid, rng)
                if rng.random() < self.mutation_rate:
                    child = rng.choice(paths)
                next_generation.append(child)
            population = next_generation

        ranked: dict[tuple[str, ...], ScoredRoute] = {}
        for path in population + paths:
            ranked[path] = self._score(path, costs)
        return sorted(ranked.values(), key=lambda route: route.objective)[:alternatives]
