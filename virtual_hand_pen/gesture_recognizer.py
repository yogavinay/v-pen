"""Maps landmark geometry to named gestures."""

from __future__ import annotations

from enum import Enum


class Gesture(Enum):
    DRAW = "draw"
    ERASE = "erase"
    PAUSE = "pause"
    CLEAR = "clear"
    SAVE = "save"
    SELECT = "select"
    IDLE = "idle"


class GestureRecognizer:
    def __init__(self, detector) -> None:
        self.detector = detector

    def get_gesture(self, hand_idx: int = 0) -> Gesture:
        up = self.detector.fingers_up(hand_idx)

        if up == [0, 1, 0, 0, 0]:
            return Gesture.DRAW
        if up == [0, 1, 1, 0, 0]:
            return Gesture.ERASE
        if up == [0, 0, 0, 0, 0]:
            return Gesture.PAUSE
        if up == [1, 1, 1, 1, 1]:
            return Gesture.CLEAR
        if up == [1, 0, 0, 0, 0]:
            return Gesture.SAVE
        return Gesture.IDLE
