"""Interpretable fuzzy inference for live edge accessibility risk."""

from __future__ import annotations

from itertools import product


def triangle(x: float, left: float, peak: float, right: float) -> float:
    if x <= left or x >= right:
        return 0.0
    if x == peak:
        return 1.0
    if x < peak:
        return (x - left) / (peak - left) if peak > left else 0.0
    return (right - x) / (right - peak) if right > peak else 0.0


def shoulder_low(x: float, end: float) -> float:
    return max(0.0, min(1.0, (end - x) / end))


def shoulder_high(x: float, start: float) -> float:
    return max(0.0, min(1.0, (x - start) / (1.0 - start)))


def _sets(x: float) -> tuple[float, float, float]:
    return shoulder_low(x, 0.45), triangle(x, 0.15, 0.5, 0.85), shoulder_high(x, 0.55)


def accessibility_risk(slope_pct: float, crowd: float, obstruction: float, forecast_blockage: float) -> float:
    """Mamdani-style min-AND / weighted centroid risk, returned in [0, 1].

    Rule consequents increase with slope, crowd, obstruction, and forecast risk.
    Strong obstruction rules receive extra weight so a blocked edge is penalized.
    """
    inputs = (
        _sets(max(0.0, min(1.0, slope_pct / 12.0))),
        _sets(max(0.0, min(1.0, crowd))),
        _sets(max(0.0, min(1.0, obstruction))),
        _sets(max(0.0, min(1.0, forecast_blockage))),
    )
    numerator = 0.0
    denominator = 0.0
    for indices in product(range(3), repeat=4):
        firing = min(inputs[axis][category] for axis, category in enumerate(indices))
        if firing == 0.0:
            continue
        slope_level, crowd_level, obstruction_level, forecast_level = indices
        # Higher obstruction and predicted risk dominate the output severity.
        severity = (
            0.08
            + 0.14 * slope_level
            + 0.16 * crowd_level
            + 0.34 * obstruction_level
            + 0.28 * forecast_level
        )
        weight = 2.0 if obstruction_level == 2 else 1.0
        activation = firing * weight
        numerator += activation * min(1.0, severity)
        denominator += activation
    return numerator / denominator if denominator else 0.0


def risk_label(risk: float) -> str:
    if risk < 0.33:
        return "Low"
    if risk < 0.62:
        return "Moderate"
    return "High"
