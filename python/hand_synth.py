"""
Hand Synth: play music by moving your hand in front of the webcam.

  - Move your hand LEFT / RIGHT  -> pitch changes
  - Move your hand UP / DOWN     -> volume changes (higher = louder)
  - Two hands: the right hand controls pitch, the left hand controls volume

Keys:  1 sine   2 saw   3 square   4 triangle   S change scale   Q or Esc quit
"""

import sys

import cv2
import mediapipe as mp
import numpy as np
import sounddevice as sd

SAMPLE_RATE = 44100
BLOCK_SIZE = 512

LOW_MIDI = 48          # C3, left edge of the screen
SPAN = 36              # 3 octaves, so the right edge is C6
X_MARGIN = 0.08        # ignore the very edges of the camera view
Y_MARGIN = 0.12

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# scale name -> semitone offsets inside an octave (None = free sliding pitch)
SCALES = {
    "Free": None,
    "Chromatic": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    "Major": [0, 2, 4, 5, 7, 9, 11],
    "Pentatonic": [0, 2, 4, 7, 9],
}
SCALE_ORDER = list(SCALES.keys())


def midi_to_freq(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def midi_to_name(m):
    m = int(round(m))
    return NOTE_NAMES[m % 12] + str(m // 12 - 1)


def notes_in_scale(scale_name):
    degrees = SCALES[scale_name]
    if degrees is None:
        return None
    return np.array(
        [m for m in range(LOW_MIDI, LOW_MIDI + SPAN + 1) if (m - LOW_MIDI) % 12 in degrees],
        dtype=float,
    )


class Voice:
    """One oscillator. The camera loop sets the targets, the audio callback follows them."""

    def __init__(self):
        self.freq_target = 440.0
        self.amp_target = 0.0
        self.freq = 440.0
        self.amp = 0.0
        self.phase = 0.0
        self.wave = "sine"

    def callback(self, outdata, frames, time_info, status):
        # Move a fraction of the way to the target each block so changes glide instead of click.
        new_freq = self.freq + (self.freq_target - self.freq) * 0.25
        new_amp = self.amp + (self.amp_target - self.amp) * 0.30
        freq = np.linspace(self.freq, new_freq, frames, endpoint=False)
        amp = np.linspace(self.amp, new_amp, frames, endpoint=False)
        self.freq, self.amp = new_freq, new_amp

        phase = self.phase + np.cumsum(2 * np.pi * freq / SAMPLE_RATE)
        self.phase = phase[-1] % (2 * np.pi)

        if self.wave == "sine":
            wave = np.sin(phase)
        elif self.wave == "saw":
            wave = 2.0 * ((phase / (2 * np.pi)) % 1.0) - 1.0
        elif self.wave == "square":
            wave = np.sign(np.sin(phase))
        else:  # triangle
            wave = 2.0 * np.abs(2.0 * ((phase / (2 * np.pi)) % 1.0) - 1.0) - 1.0

        outdata[:, 0] = (wave * amp * 0.35).astype(np.float32)


def draw_overlay(frame, notes, scale_name, wave, midi, volume, hands_found):
    h, w = frame.shape[:2]

    # tick marks along the bottom show where each note sits
    for m in range(LOW_MIDI, LOW_MIDI + SPAN + 1):
        in_scale = notes is not None and m in notes
        is_c = (m - LOW_MIDI) % 12 == 0
        if not (in_scale or is_c):
            continue
        x = int((X_MARGIN + (m - LOW_MIDI) / SPAN * (1 - 2 * X_MARGIN)) * w)
        cv2.line(frame, (x, h - 40), (x, h - 10), (255, 174, 43) if is_c else (200, 200, 200), 2 if is_c else 1)
        if is_c:
            cv2.putText(frame, midi_to_name(m), (x - 12, h - 46), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 174, 43), 1)

    # volume bar on the left
    top, bottom = int(Y_MARGIN * h), int((1 - Y_MARGIN) * h)
    cv2.rectangle(frame, (14, top), (34, bottom), (80, 80, 80), 1)
    fill = int(bottom - (bottom - top) * volume)
    cv2.rectangle(frame, (14, fill), (34, bottom), (198, 211, 70), -1)

    label = "Show your hand to the camera" if not hands_found else midi_to_name(midi)
    cv2.putText(frame, label, (50, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    info = "wave: %s   scale: %s   [1-4] wave  [S] scale  [Q] quit" % (wave, scale_name)
    cv2.putText(frame, info, (50, 68), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (210, 210, 210), 1)


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Could not open the webcam. Close other apps that use it and try again.")
        sys.exit(1)

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        max_num_hands=2,
        model_complexity=0,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.5,
    )

    voice = Voice()
    scale_index = 2  # start on Major so it sounds good right away
    notes = notes_in_scale(SCALE_ORDER[scale_index])
    midi, volume = LOW_MIDI, 0.0

    with sd.OutputStream(
        samplerate=SAMPLE_RATE, blocksize=BLOCK_SIZE, channels=1,
        dtype="float32", callback=voice.callback,
    ):
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)  # mirror so it feels like a mirror
            result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

            centers = []
            if result.multi_hand_landmarks:
                for hl in result.multi_hand_landmarks:
                    mp_draw.draw_landmarks(frame, hl, mp_hands.HAND_CONNECTIONS)
                    p = hl.landmark[9]  # base of the middle finger, a steady point in the palm
                    centers.append((p.x, p.y))

            hands_found = len(centers) > 0
            if hands_found:
                centers.sort(key=lambda c: c[0])
                pitch_hand = centers[-1]   # rightmost on screen (your right hand if two)
                volume_hand = centers[0] if len(centers) > 1 else centers[0]

                t = np.clip((pitch_hand[0] - X_MARGIN) / (1 - 2 * X_MARGIN), 0, 1)
                midi = LOW_MIDI + t * SPAN
                if notes is not None:
                    midi = notes[np.argmin(np.abs(notes - midi))]

                v = np.clip(1 - (volume_hand[1] - Y_MARGIN) / (1 - 2 * Y_MARGIN), 0, 1)
                volume = float(v) ** 1.5

                voice.freq_target = midi_to_freq(midi)
                voice.amp_target = volume
            else:
                voice.amp_target = 0.0
                volume = 0.0

            draw_overlay(frame, notes, SCALE_ORDER[scale_index], voice.wave, midi, volume, hands_found)
            cv2.imshow("Hand Synth", frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (27, ord("q")):
                break
            elif key == ord("1"):
                voice.wave = "sine"
            elif key == ord("2"):
                voice.wave = "saw"
            elif key == ord("3"):
                voice.wave = "square"
            elif key == ord("4"):
                voice.wave = "triangle"
            elif key == ord("s"):
                scale_index = (scale_index + 1) % len(SCALE_ORDER)
                notes = notes_in_scale(SCALE_ORDER[scale_index])

    cap.release()
    hands.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
