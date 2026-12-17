"""Synthetic, step-free campus graph used by the course demonstration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator


@dataclass(frozen=True)
class Node:
    node_id: str
    name: str


@dataclass(frozen=True)
class Edge:
    edge_id: str
    start: str
    end: str
    distance_m: float
    slope_pct: float
    roughness: float
    step_free: bool = True


NODES: dict[str, Node] = {
    "gate": Node("gate", "Main Gate"),
    "quad": Node("quad", "Central Quad"),
    "ramp": Node("ramp", "North Ramp"),
    "library": Node("library", "Library Walk"),
    "science": Node("science", "Science Block"),
    "garden": Node("garden", "Accessible Garden"),
    "auditorium": Node("auditorium", "Auditorium"),
    "admin": Node("admin", "Administration"),
}

EDGES: tuple[Edge, ...] = (
    Edge("e_gate_quad", "gate", "quad", 42, 2.0, 0.20),
    Edge("e_gate_ramp", "gate", "ramp", 58, 1.2, 0.15),
    Edge("e_quad_ramp", "quad", "ramp", 31, 3.5, 0.35),
    Edge("e_quad_library", "quad", "library", 46, 1.8, 0.18),
    Edge("e_ramp_library", "ramp", "library", 34, 1.0, 0.12),
    Edge("e_quad_science", "quad", "science", 63, 4.0, 0.30),
    Edge("e_library_science", "library", "science", 39, 2.5, 0.20),
    Edge("e_ramp_garden", "ramp", "garden", 37, 0.8, 0.10),
    Edge("e_garden_auditorium", "garden", "auditorium", 48, 1.4, 0.16),
    Edge("e_library_auditorium", "library", "auditorium", 55, 2.0, 0.22),
    Edge("e_science_auditorium", "science", "auditorium", 44, 3.0, 0.25),
    Edge("e_auditorium_admin", "auditorium", "admin", 51, 1.5, 0.14),
    Edge("e_science_admin", "science", "admin", 42, 2.2, 0.19),
    Edge("e_library_admin", "library", "admin", 91, 1.1, 0.12),
)


def adjacency() -> dict[str, list[tuple[str, Edge]]]:
    graph = {node_id: [] for node_id in NODES}
    for edge in EDGES:
        graph[edge.start].append((edge.end, edge))
        graph[edge.end].append((edge.start, edge))
    return graph


def all_simple_paths(start: str, destination: str, max_edges: int = 8) -> list[tuple[str, ...]]:
    """Enumerate simple, step-free routes for a small campus graph."""
    if start not in NODES or destination not in NODES:
        raise ValueError(f"Unknown node. Choose from: {', '.join(NODES)}")
    if start == destination:
        return [(start,)]
    graph = adjacency()
    paths: list[tuple[str, ...]] = []

    def visit(current: str, path: tuple[str, ...]) -> None:
        if current == destination:
            paths.append(path)
            return
        if len(path) - 1 >= max_edges:
            return
        for neighbor, edge in graph[current]:
            if edge.step_free and neighbor not in path:
                visit(neighbor, path + (neighbor,))

    visit(start, (start,))
    if not paths:
        raise ValueError(f"No step-free route found from {start} to {destination}")
    return paths


def edges_for_path(path: tuple[str, ...]) -> list[Edge]:
    graph = adjacency()
    result: list[Edge] = []
    for a, b in zip(path, path[1:]):
        edge = next((edge for neighbor, edge in graph[a] if neighbor == b), None)
        if edge is None:
            raise ValueError(f"Invalid path segment: {a} -> {b}")
        result.append(edge)
    return result


def path_name(path: tuple[str, ...]) -> str:
    return " -> ".join(NODES[node].name for node in path)


def iter_pairs() -> Iterator[tuple[str, str]]:
    for edge in EDGES:
        yield edge.start, edge.end
