"""MediaPipe Hand Landmarker (Tasks API) — works with mediapipe 0.10+."""

from __future__ import annotations

import os
import urllib.request

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python.vision import drawing_utils
from mediapipe.tasks.python.vision import hand_landmarker as hl_module

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)
_PKG_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MODEL_PATH = os.path.join(_PKG_DIR, "models", "hand_landmarker.task")


def _ensure_model(path: str) -> None:
    if os.path.isfile(path) and os.path.getsize(path) > 1000:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    urllib.request.urlretrieve(MODEL_URL, path)


class HandDetector:
    TIP_IDS = [4, 8, 12, 16, 20]
    PIP_IDS = [3, 6, 10, 14, 18]

    def __init__(
        self,
        max_hands: int = 1,
        detection_conf: float = 0.75,
        tracking_conf: float = 0.75,
        model_path: str | None = None,
    ) -> None:
        _ensure_model(DEFAULT_MODEL_PATH)
        path = model_path or DEFAULT_MODEL_PATH
        if not os.path.isfile(path):
            raise FileNotFoundError(
                f"Hand model not found at {path}. Delete the file to re-download."
            )

        BaseOptions = mp.tasks.BaseOptions
        options = hl_module.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=path),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_conf,
            min_hand_presence_confidence=detection_conf,
            min_tracking_confidence=tracking_conf,
        )
        self._landmarker = hl_module.HandLandmarker.create_from_options(options)
        self._timestamp_ms = 0
        self._last_result: hl_module.HandLandmarkerResult | None = None
        self.landmarks: list[list[tuple[int, int]]] = []

    def find_hands(self, frame, draw: bool = True):
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb = np.ascontiguousarray(rgb)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        self._timestamp_ms += 33
        self._last_result = self._landmarker.detect_for_video(mp_image, self._timestamp_ms)

        self.landmarks = []
        if not self._last_result.hand_landmarks:
            return frame

        for hand_lms in self._last_result.hand_landmarks:
            if draw:
                drawing_utils.draw_landmarks(
                    frame,
                    hand_lms,
                    hl_module.HandLandmarksConnections.HAND_CONNECTIONS,
                )
            self.landmarks.append(
                [(int(lm.x * w), int(lm.y * h)) for lm in hand_lms]
            )
        return frame

    def get_finger_tip(self, hand_idx: int = 0, finger: int = 8):
        if self.landmarks and len(self.landmarks) > hand_idx:
            return self.landmarks[hand_idx][finger]
        return None

    def get_landmark(self, hand_idx: int = 0, idx: int = 0):
        if self.landmarks and len(self.landmarks) > hand_idx:
            return self.landmarks[hand_idx][idx]
        return None

    def fingers_up(self, hand_idx: int = 0) -> list[int]:
        if not self.landmarks or len(self.landmarks) <= hand_idx:
            return [0, 0, 0, 0, 0]
        lm = self.landmarks[hand_idx]
        up: list[int] = []
        up.append(1 if lm[4][0] < lm[3][0] else 0)
        for tip, pip in zip(self.TIP_IDS[1:], self.PIP_IDS[1:]):
            up.append(1 if lm[tip][1] < lm[pip][1] else 0)
        return up

    @property
    def confidence(self) -> float:
        if (
            self._last_result
            and self._last_result.handedness
            and self._last_result.handedness[0]
        ):
            cat = self._last_result.handedness[0][0]
            if cat.score is not None:
                return float(cat.score)
        return 0.0

    def close(self) -> None:
        self._landmarker.close()
