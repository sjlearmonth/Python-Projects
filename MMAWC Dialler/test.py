import sounddevice as sd
import numpy as np

DEVICE = 1       # BlackHole 2ch
SAMPLE_RATE = 48000

print("Listening to BlackHole...")
print("Press Phone keypad buttons now.")
print("Press Ctrl+C to stop.\n")


def callback(indata, frames, time, status):
    if status:
        print(status)

    rms = np.sqrt(np.mean(indata ** 2))

    if rms > 0.001:
        print(f"BlackHole RMS: {rms:.6f}")


with sd.InputStream(
        device=DEVICE,
        channels=2,
        samplerate=SAMPLE_RATE,
        callback=callback):

    while True:
        sd.sleep(1000)