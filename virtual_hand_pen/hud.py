"""Heads-up display: FPS, tool, brush, confidence bar."""

from __future__ import annotations

import cv2


class HUD:
    def __init__(self, frame_w: int, frame_h: int) -> None:
        self.w = frame_w
        self.h = frame_h

    def draw_confidence_bar(self, frame, conf: float, x: int, y: int, w: int = 120, h: int = 12) -> None:
        conf = max(0.0, min(1.0, conf))
        cv2.rectangle(frame, (x, y), (x + w, y + h), (60, 60, 60), -1)
        fill = int(w * conf)
        cv2.rectangle(frame, (x, y), (x + fill, y + h), (0, 200, 100), -1)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (200, 200, 200), 1)

    def draw(
        self,
        frame,
        *,
        fps: float,
        gesture_label: str,
        brush_size: int,
        brush_shape: str,
        stroke_alpha: float,
        light_canvas: bool,
        confidence: float,
    ) -> None:
        cv2.putText(
            frame,
            f"FPS: {int(fps)}",
            (10, self.h - 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (220, 220, 220),
            2,
        )
        cv2.putText(
            frame,
            f"Tool: {gesture_label}  |  Brush: {brush_size}px  {brush_shape}  a={stroke_alpha:.2f}",
            (10, self.h - 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (200, 200, 200),
            1,
        )
        mode = "Light canvas" if light_canvas else "Dark canvas"
        cv2.putText(
            frame,
            f"{mode}  |  Swatch: hover top bar  |  Pinch: cycle color",
            (10, self.h - 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (180, 180, 180),
            1,
        )
        bar_x = self.w - 200
        cv2.putText(
            frame,
            "Detection",
            (bar_x, self.h - 58),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (200, 200, 200),
            1,
        )
        self.draw_confidence_bar(frame, confidence, bar_x, self.h - 48)
        cv2.putText(
            frame,
            f"{confidence:.0%}",
            (bar_x + 125, self.h - 38),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (220, 220, 220),
            1,
        )
