# Hand Synth

A synthesizer you play with your hand, like a theremin. Open the page, allow the camera, and move your hand in front of it.

- Left and right changes the pitch (C3 to C6).
- Up and down changes the volume. Higher is louder.
- With two hands, the right hand sets pitch and the left hand sets volume.

Hand tracking uses MediaPipe Hands in the browser and the sound comes from the Web Audio API. The camera video stays on your device and is never uploaded.

## Run it locally

Camera access needs HTTPS or localhost:

```
python -m http.server 8000
```

Then open http://localhost:8000.

## Hosting

This is a static site with no build step. On Vercel, import the repo and deploy with the default settings.

## Python version

A desktop version that uses OpenCV and a local webcam is on the `python-version` branch.
