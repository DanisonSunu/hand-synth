# Hand Synth

A synthesizer you play with your hand, like a theremin. The webcam tracks your hand and the position of your palm decides the sound.

## Setup

You need Python 3.9 to 3.12 and a webcam.

```
pip install -r requirements.txt
python hand_synth.py
```

## How to play

| Movement | Effect |
|---|---|
| Hand left / right | Pitch (C3 on the left to C6 on the right) |
| Hand up / down | Volume (higher is louder) |
| Two hands | Right hand sets pitch, left hand sets volume |
| No hand visible | Silence |

Keys: `1` sine, `2` saw, `3` square, `4` triangle, `S` change scale (Free, Chromatic, Major, Pentatonic), `Q` or `Esc` to quit.

Start on Major or Pentatonic: every note you land on sounds good. Switch to Free for a real theremin glide.

## How it works

1. OpenCV grabs each webcam frame and mirrors it.
2. MediaPipe Hands finds 21 landmarks per hand. The project uses landmark 9 (base of the middle finger) because it stays steady when the fingers move.
3. The x position is mapped to a MIDI note number, then snapped to the nearest note in the chosen scale. The y position is mapped to volume.
4. A small oscillator in `sounddevice` turns frequency and volume into audio. Changes are smoothed so the sound glides and does not click.

## Troubleshooting

- **Camera does not open:** close Zoom, Teams or any browser tab using the camera.
- **No sound:** check your system output device. Run `python -m sounddevice` to list audio devices.
- **Laggy tracking:** use a well-lit room and keep your hand against a plain background.
- **mediapipe install fails:** use Python 3.10 to 3.12.

## Ideas to extend

- Use the thumb and index finger distance (pinch) to control a filter or vibrato.
- Add an echo effect or a second oscillator.
- Record the notes you play and save them as a MIDI file.
