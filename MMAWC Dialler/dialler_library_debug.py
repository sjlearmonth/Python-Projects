import pyautogui
import time
import sounddevice as sd
import numpy as np
import threading


BLACKHOLE_DEVICE = 1
SAMPLE_RATE = 48000

max_rms = 0.0
rms_lock = threading.Lock()


def audio_callback(indata, frames, time_info, status):
    global max_rms

    if status:
        print(status)

    rms = np.sqrt(np.mean(indata ** 2))

    with rms_lock:
        if rms > max_rms:
            max_rms = rms


def dial_free_entry_number(number):

    global max_rms

    keypad = {
        "1": (980, 291),
        "2": (1073, 291),
        "3": (1166, 291),

        "4": (980, 374),
        "5": (1073, 374),
        "6": (1166, 374),

        "7": (980, 456),
        "8": (1073, 456),
        "9": (1166, 456),

        "*": (980, 539),
        "0": (1073, 539),
        "#": (1166, 539),
    }

    print("Listening to BlackHole...")

    with sd.InputStream(
        device=BLACKHOLE_DEVICE,
        channels=2,
        samplerate=SAMPLE_RATE,
        callback=audio_callback
    ):

        time.sleep(0.5)

        for digit in number:

            x, y = keypad[digit]

            with rms_lock:
                max_rms = 0.0

            pyautogui.click(x, y)

            # Allow enough time to capture the DTMF tone
            time.sleep(0.15)

            with rms_lock:
                detected_rms = max_rms

            print(
                f"Digit {digit}: "
                f"BlackHole max RMS = {detected_rms:.6f}"
            )

            time.sleep(0.05)