"""Virtual Hand Pen — entry point and main loop."""

from __future__ import annotations

import os
import sys
import time

import cv2

from canvas_engine import CanvasEngine
from color_palette import ColorPalette
from gesture_recognizer import Gesture, GestureRecognizer
from hand_detector import HandDetector
from hud import HUD
from utils import ExponentialSmoother, euclidean, timestamp_filename

SAVE_DIR = os.path.join(os.path.dirname(__file__), "saved_drawings")
PINCH_PX = 40
GESTURE_COOLDOWN_CLEAR = 30
GESTURE_COOLDOWN_SAVE = 60
PINCH_COOLDOWN = 15


def main() -> None:
    os.makedirs(SAVE_DIR, exist_ok=True)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Could not open camera 0.", file=sys.stderr)
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    detector = HandDetector()
    recognizer = GestureRecognizer(detector)
    canvas = CanvasEngine(w, h)
    palette = ColorPalette()
    smoother = ExponentialSmoother(alpha=0.6)
    hud = HUD(w, h)

    prev_time = time.time()
    gesture_cooldown = 0
    pinch_cooldown = 0
    light_canvas = False
    brush_shapes = ("round", "square", "calligraphy")
    shape_idx = 0
    last_swatch_idx = -1

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        frame = detector.find_hands(frame, draw=True)

        thumb_tip = detector.get_landmark(0, 4)
        index_tip = detector.get_finger_tip(0, 8)
        pinch_dist = euclidean(thumb_tip, index_tip)

        gesture = recognizer.get_gesture()
        tip = smoother.smooth(index_tip)

        pinch_active = pinch_dist < PINCH_PX and thumb_tip and index_tip
        if pinch_active and pinch_cooldown == 0:
            palette.cycle()
            canvas.color = palette.current_color
            canvas.lift_pen()
            smoother.reset()
            pinch_cooldown = PINCH_COOLDOWN
            gesture = Gesture.SELECT

        if pinch_cooldown > 0:
            pinch_cooldown -= 1

        hit = palette.check_selection(tip)
        if hit is not None:
            sw_i, sw_color = hit
            if sw_i != last_swatch_idx:
                last_swatch_idx = sw_i
                canvas.color = sw_color
                canvas.lift_pen()
                smoother.reset()
        else:
            last_swatch_idx = -1

        if not pinch_active:
            if gesture == Gesture.DRAW and tip:
                canvas.draw(tip, erase=False)
            elif gesture == Gesture.ERASE and tip:
                canvas.draw(tip, erase=True)
            elif gesture == Gesture.PAUSE:
                canvas.lift_pen()
                smoother.reset()
            elif gesture == Gesture.CLEAR and gesture_cooldown == 0:
                canvas.clear()
                gesture_cooldown = GESTURE_COOLDOWN_CLEAR
            elif gesture == Gesture.SAVE and gesture_cooldown == 0:
                path = os.path.join(SAVE_DIR, timestamp_filename())
                canvas.save(path)
                print(f"Saved: {path}")
                gesture_cooldown = GESTURE_COOLDOWN_SAVE

        if gesture not in (Gesture.CLEAR, Gesture.SAVE):
            gesture_cooldown = max(0, gesture_cooldown - 1)

        now = time.time()
        fps = 1.0 / (now - prev_time + 1e-9)
        prev_time = now

        output = canvas.blend(frame)
        palette.draw_palette(output)

        hud.draw(
            output,
            fps=fps,
            gesture_label=gesture.value.upper(),
            brush_size=canvas.brush_size,
            brush_shape=canvas.brush_shape,
            stroke_alpha=canvas.stroke_alpha,
            light_canvas=light_canvas,
            confidence=detector.confidence,
        )

        cv2.imshow("Virtual Hand Pen", output)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("c"):
            canvas.clear()
        if key == ord("s"):
            path = os.path.join(SAVE_DIR, timestamp_filename())
            canvas.save(path)
            print(f"Saved: {path}")
        if key == ord("z"):
            canvas.undo()
        if key == ord("y"):
            canvas.redo()
        if key in (ord("+"), ord("=")):
            canvas.brush_size = min(50, canvas.brush_size + 2)
        if key == ord("-"):
            canvas.brush_size = max(2, canvas.brush_size - 2)
        if key == ord("b"):
            light_canvas = not light_canvas
            canvas.set_light_canvas(light_canvas)
        if key == ord("v"):
            a = canvas.stroke_alpha + 0.15
            canvas.stroke_alpha = min(1.0, a)
        if key == ord("n"):
            canvas.stroke_alpha = max(0.2, canvas.stroke_alpha - 0.15)
        if key == ord("r"):
            shape_idx = (shape_idx + 1) % len(brush_shapes)
            canvas.brush_shape = brush_shapes[shape_idx]

    cap.release()
    cv2.destroyAllWindows()
    detector.close()


if __name__ == "__main__":
    main()
