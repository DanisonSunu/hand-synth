# Hand Synth

A synthesizer you play with your hand, like a theremin. Move your hand left and right for pitch, up and down for volume.

There are two versions of the same idea:

| Version | Where | Run it |
|---|---|---|
| Web | `public/index.html` | Open the hosted site, or serve the folder locally. Works in a browser with a webcam. |
| Python | `python/` | `pip install -r python/requirements.txt` then `python python/hand_synth.py` |

## Web version

Hand tracking uses MediaPipe Hands in the browser and the sound comes from the Web Audio API. Nothing is uploaded: the camera video stays on your device.

It needs HTTPS (or localhost) for camera access. To run it locally:

```
python -m http.server 8000 --directory public
```

Then open http://localhost:8000.

## Hosting on Vercel

It is a static site, so there is no build step. Import the repo in Vercel, leave the framework as "Other" and deploy.

## Python version

See `python/README.md` for setup, controls and how it works.
