"""Drawing surface, undo/redo, brush rendering."""

from __future__ import annotations

from collections import deque

import cv2
import numpy as np


class CanvasEngine:
    def __init__(self, width: int, height: int, max_undo: int = 20) -> None:
        self.w, self.h = width, height
        self.bg_color = (0, 0, 0)
        self.canvas = np.zeros((height, width, 3), np.uint8)
        self.undo_stack: deque[np.ndarray] = deque(maxlen=max_undo)
        self.redo_stack: deque[np.ndarray] = deque(maxlen=max_undo)
        self.prev_point: tuple[int, int] | None = None
        self.color = (0, 255, 0)
        self.brush_size = 8
        self.eraser_size = 40
        self.brush_shape = "round"
        self.stroke_alpha = 1.0
        self._stroke_started = False

    def set_light_canvas(self, enabled: bool) -> None:
        self.bg_color = (255, 255, 255) if enabled else (0, 0, 0)
        self.canvas[:] = self.bg_color
        self.prev_point = None
        self._stroke_started = False
        self.undo_stack.clear()
        self.redo_stack.clear()

    def _is_ink_pixel(self, bgr: np.ndarray) -> np.ndarray:
        """Mask of pixels that differ from background (for blending)."""
        diff = cv2.absdiff(self.canvas, np.full_like(self.canvas, self.bg_color))
        return np.any(diff > 8, axis=2).astype(np.uint8) * 255

    def _save_undo(self) -> None:
        self.undo_stack.append(self.canvas.copy())
        self.redo_stack.clear()

    def _draw_segment(
        self,
        p0: tuple[int, int],
        p1: tuple[int, int],
        color: tuple[int, int, int],
        size: int,
        erase: bool,
    ) -> None:
        if erase:
            cv2.line(self.canvas, p0, p1, self.bg_color, size, cv2.LINE_AA)
            return
        if self.stroke_alpha >= 0.99:
            line_type = cv2.LINE_AA if self.brush_shape == "round" else cv2.LINE_8
            cv2.line(self.canvas, p0, p1, color, size, line_type)
            return
        overlay = self.canvas.copy()
        line_type = cv2.LINE_AA if self.brush_shape == "round" else cv2.LINE_8
        cv2.line(overlay, p0, p1, color, size, line_type)
        self.canvas = cv2.addWeighted(
            overlay,
            self.stroke_alpha,
            self.canvas,
            1.0 - self.stroke_alpha,
            0,
        )

    def draw(self, point: tuple[int, int] | None, erase: bool = False) -> None:
        if point is None:
            return
        if not self._stroke_started:
            self._save_undo()
            self._stroke_started = True
        if self.prev_point:
            color = (0, 0, 0) if erase else self.color
            size = self.eraser_size if erase else self.brush_size
            if self.brush_shape == "calligraphy" and not erase:
                size = max(2, int(self.brush_size * 1.6))
            self._draw_segment(self.prev_point, point, color, size, erase)
        self.prev_point = point

    def lift_pen(self) -> None:
        self.prev_point = None
        self._stroke_started = False

    def clear(self) -> None:
        self._save_undo()
        self.canvas[:] = self.bg_color
        self.prev_point = None
        self._stroke_started = False

    def undo(self) -> None:
        if self.undo_stack:
            self.redo_stack.append(self.canvas.copy())
            self.canvas = self.undo_stack.pop()
            self.prev_point = None
            self._stroke_started = False

    def redo(self) -> None:
        if self.redo_stack:
            self.undo_stack.append(self.canvas.copy())
            self.canvas = self.redo_stack.pop()
            self.prev_point = None
            self._stroke_started = False

    def blend(self, frame, alpha: float = 0.5):
        mask = self._is_ink_pixel(self.canvas)
        if not np.any(mask):
            return frame
        mask_3 = cv2.merge([mask, mask, mask])
        canvas_vis = cv2.bitwise_and(self.canvas, mask_3)
        frame_bg = cv2.bitwise_and(frame, cv2.bitwise_not(mask_3))
        composed = cv2.add(frame_bg, canvas_vis)
        if alpha < 1.0:
            composed = cv2.addWeighted(composed, alpha, frame, 1.0 - alpha, 0)
        return composed

    def save(self, path: str) -> None:
        cv2.imwrite(path, self.canvas)
