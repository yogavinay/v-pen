"""On-screen color swatches."""

from __future__ import annotations

import cv2

COLORS = {
    "Green": (0, 255, 0),
    "Blue": (255, 100, 0),
    "Red": (0, 0, 255),
    "Yellow": (0, 255, 255),
    "White": (255, 255, 255),
    "Cyan": (255, 255, 0),
    "Magenta": (180, 0, 180),
    "Orange": (0, 165, 255),
}


class ColorPalette:
    SWATCH_W = 60
    SWATCH_H = 40
    Y_TOP = 10

    def __init__(self) -> None:
        self.names = list(COLORS.keys())
        self.colors = list(COLORS.values())
        self.selected = 0

    def draw_palette(self, frame):
        for i, color in enumerate(self.colors):
            x = 10 + i * (self.SWATCH_W + 5)
            thickness = 4 if i == self.selected else 1
            cv2.rectangle(
                frame,
                (x, self.Y_TOP),
                (x + self.SWATCH_W, self.Y_TOP + self.SWATCH_H),
                color,
                -1,
            )
            cv2.rectangle(
                frame,
                (x, self.Y_TOP),
                (x + self.SWATCH_W, self.Y_TOP + self.SWATCH_H),
                (255, 255, 255),
                thickness,
            )
        return frame

    def check_selection(self, point):
        """Return (swatch_index, BGR) if fingertip is over a swatch, else None."""
        if point is None:
            return None
        x, y = point
        if self.Y_TOP <= y <= self.Y_TOP + self.SWATCH_H:
            for i in range(len(self.colors)):
                sx = 10 + i * (self.SWATCH_W + 5)
                if sx <= x <= sx + self.SWATCH_W:
                    self.selected = i
                    return (i, self.colors[i])
        return None

    @property
    def current_color(self):
        return self.colors[self.selected]

    def cycle(self) -> None:
        self.selected = (self.selected + 1) % len(self.colors)
