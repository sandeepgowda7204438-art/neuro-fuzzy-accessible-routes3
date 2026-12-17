"""A tiny trainable one-hidden-layer neural network (standard library only)."""

from __future__ import annotations

import math
import random

Features = tuple[float, float, float, float]


def _sigmoid(value: float) -> float:
    value = max(-30.0, min(30.0, value))
    return 1.0 / (1.0 + math.exp(-value))


def _synthetic_probability(x: Features) -> float:
    crowd, obstruction, slope, roughness = x
    logit = -4.2 + 2.9 * crowd + 4.2 * obstruction + 1.25 * slope + 1.65 * roughness
    logit += 1.15 * crowd * obstruction
    return _sigmoid(logit)


class BlockageNetwork:
    """MLP with four input units, six sigmoid hidden units, and one output."""

    def __init__(self, seed: int = 17) -> None:
        rng = random.Random(seed)
        self.w1 = [[rng.uniform(-0.7, 0.7) for _ in range(4)] for _ in range(6)]
        self.b1 = [rng.uniform(-0.25, 0.25) for _ in range(6)]
        self.w2 = [rng.uniform(-0.7, 0.7) for _ in range(6)]
        self.b2 = 0.0
        self.fit(seed=seed)

    def predict(self, x: Features) -> float:
        hidden = [_sigmoid(self.b1[j] + sum(self.w1[j][i] * x[i] for i in range(4))) for j in range(6)]
        return _sigmoid(self.b2 + sum(self.w2[j] * hidden[j] for j in range(6)))

    def fit(self, samples: int = 520, epochs: int = 32, learning_rate: float = 0.12, seed: int = 17) -> None:
        """Train on reproducible generated examples labeled by a nonlinear event model."""
        rng = random.Random(seed)
        data: list[tuple[Features, float]] = []
        for _ in range(samples):
            x: Features = (rng.random(), rng.random(), rng.random(), rng.random())
            data.append((x, 1.0 if rng.random() < _synthetic_probability(x) else 0.0))

        for _ in range(epochs):
            rng.shuffle(data)
            for x, target in data:
                hidden = [_sigmoid(self.b1[j] + sum(self.w1[j][i] * x[i] for i in range(4))) for j in range(6)]
                output = _sigmoid(self.b2 + sum(self.w2[j] * hidden[j] for j in range(6)))
                output_delta = output - target
                hidden_deltas = [output_delta * self.w2[j] * hidden[j] * (1.0 - hidden[j]) for j in range(6)]
                self.w2 = [self.w2[j] - learning_rate * output_delta * hidden[j] for j in range(6)]
                self.b2 -= learning_rate * output_delta
                for j in range(6):
                    for i in range(4):
                        self.w1[j][i] -= learning_rate * hidden_deltas[j] * x[i]
                    self.b1[j] -= learning_rate * hidden_deltas[j]


def feature_vector(crowd: float, obstruction: float, slope_pct: float, roughness: float) -> Features:
    return (
        _clamp01(crowd),
        _clamp01(obstruction),
        _clamp01(slope_pct / 12.0),
        _clamp01(roughness),
    )


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))
