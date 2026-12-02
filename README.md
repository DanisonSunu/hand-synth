# Air Strings

Pluck invisible strings in the air. Sweep your hand across the camera view and the strings sound, like strumming a harp without touching it.

- Low notes are on the left, high notes on the right.
- Move faster for a louder pluck. Move one finger slowly to pick a single string.
- Choose Harp or Guitar, and a Pentatonic, Major or Minor scale.

Hand tracking uses MediaPipe Hands in the browser. The sound is a plucked-string model (Karplus-Strong) made with the Web Audio API. The camera video stays on your device and is never uploaded.

## Sign Reader

A second page, at `/sign`, lets you teach the browser your own hand signs and then spell words with them. Each hand is turned into 63 numbers (21 points in 3D), scaled so distance from the camera does not matter, and matched against your recordings with k-nearest-neighbours. The Test accuracy button checks it by predicting each recording using only your other recordings.

## Run it locally

Camera access needs HTTPS or localhost:

```
python -m http.server 8000
```

Then open http://localhost:8000.

## Hosting

This is a static site with no build step. On Vercel, import the repo and deploy with the default settings.

## Python version

An older desktop theremin version that uses OpenCV and a local webcam is on the `python-version` branch.
