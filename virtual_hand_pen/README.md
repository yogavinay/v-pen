# Virtual Hand Pen

Air canvas: draw in front of your webcam with hand gestures (Python, OpenCV, MediaPipe).

## Setup

```bash
cd virtual_hand_pen
pip install -r requirements.txt
python main.py
```

## Gestures

| Gesture        | Action        |
|----------------|---------------|
| Index only up  | Draw          |
| Index + middle | Erase         |
| Fist           | Lift pen      |
| Open palm      | Clear canvas  |
| Thumb only up  | Save PNG      |
| Thumb + index pinch (< ~40px) | Next color |

Hover the index tip over the top color bar to pick a color.

## Keys

| Key | Action        |
|-----|---------------|
| Q   | Quit          |
| S   | Save          |
| C   | Clear         |
| Z   | Undo          |
| Y   | Redo          |
| + / = | Thicker brush |
| -   | Thinner brush |
| B   | Toggle light/dark canvas |
| V   | Increase stroke opacity    |
| N   | Decrease stroke opacity    |
| R   | Cycle brush shape (round / square / calligraphy) |

Drawings are saved under `saved_drawings/` with a timestamp filename.

## Notes

- Mirror mode is on by default (`cv2.flip` horizontally).
- If thumb-up or finger counts feel wrong, adjust your distance to the camera or tune `HandDetector` detection confidence in `main.py`.
