"""Helpers: smoothing, geometry, timestamps."""

from __future__ import annotations

import math
from datetime import datetime


def euclidean(a: tuple[int, int] | None, b: tuple[int, int] | None) -> float:
    if a is None or b is None:
        return float("inf")
    return math.hypot(a[0] - b[0], a[1] - b[1])


def timestamp_filename(prefix: str = "drawing", ext: str = "png") -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{ts}.{ext}"


class ExponentialSmoother:
    """Reduces jitter from raw landmark coordinates."""

    def __init__(self, alpha: float = 0.5) -> None:
        self.alpha = alpha
        self.prev: tuple[int, int] | None = None

    def smooth(self, point: tuple[int, int] | None) -> tuple[int, int] | None:
        if point is None:
            self.prev = None
            return None
        if self.prev is None:
            self.prev = point
            return point
        sx = int(self.alpha * point[0] + (1 - self.alpha) * self.prev[0])
        sy = int(self.alpha * point[1] + (1 - self.alpha) * self.prev[1])
        self.prev = (sx, sy)
        return (sx, sy)

    def reset(self) -> None:
        self.prev = None
