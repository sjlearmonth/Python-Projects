import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import time

############################################################
#
#  The purpose of this program is to record the live Make Me
#  A Winner competition line for free telephone entries using
#  the BlackHole 2 channel recording module while calling the
#  competition line via my iPhone 12 Pro. Gain is applied to
#  the recording if necessary and it is then down-sampled
#  from 24Khz to 8Kz and saved as NumPy float32 values in a
#  .WAV file.
#
#############################################################

def find_blackhole_device():

    devices = sd.query_devices()

    for device_number, device in enumerate(devices):

        if "BlackHole 2ch" in device["name"]:

            return device_number

    raise RuntimeError("BlackHole 2ch audio device not found")

BLACKHOLE_DEVICE = find_blackhole_device()
SAMPLE_RATE = 48_000
RECORD_DURATION = 10
START_DELAY = 10
# RECORDED_FILENAME = "../Master/resources/full_dialogues/maximum_entries_reached/MAXIMUM_ENTRIES_REACHED.wav"
RECORDED_FILENAME = ("../Master/resources/full_dialogues/free_entries_remaining"
                     "/FREE_ENTRIES_REMAINING_ORIG_NEW.wav")

print("*******************************************")
print("      BlackHole 2ch Recording Tool         ")
print("*******************************************")
print()

print(f"BLACKHOLE_DEVICE: {BLACKHOLE_DEVICE}")
print(f"SAMPLE_RATE:      {SAMPLE_RATE:_}Hz")
print(f"RECORD_DURATION:  {RECORD_DURATION} seconds")
print(f"START_DELAY:      {START_DELAY} seconds")

print()

for i in range(START_DELAY):

    if i < START_DELAY - 1:

        print(f"\rRecording for {RECORD_DURATION} seconds will start in {START_DELAY - i} seconds", end="")

    else:

        print(f"\rRecording for {RECORD_DURATION} seconds will start in {START_DELAY - i} second", end="")

    time.sleep(1.0)

audio_48k = sd.rec(
    int(RECORD_DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=2,
    dtype="float32",
    device=BLACKHOLE_DEVICE
)

print()
for i in range(RECORD_DURATION):

    if i < RECORD_DURATION - 1:

        print(f"\rNow recording for {RECORD_DURATION - i} seconds", end="")

    else:

        print(f"\rNow recording for {RECORD_DURATION - i} second", end="")

    time.sleep(1.0)

sd.wait()

print()
print(f"Recording for {RECORD_DURATION} seconds has now finished")

print()
print(f"Recording saved to file: {RECORDED_FILENAME}")

audio_48k_float32 = np.asarray(audio_48k, dtype=np.float32)

max_abs_audio = np.max(np.abs(audio_48k_float32))

print()
max_abs = float(np.max(np.abs(audio_48k_float32)))
print(f"Max Abs BEFORE gain: {max_abs:.2f}")


TARGET_LEVEL = 0.95

if 0 < max_abs_audio < 0.67:

    print(f"Max Abs is less than 0.25")

    gain = TARGET_LEVEL / max_abs_audio

    audio_48k_float32 *= gain

else:

    pass

print()
max_abs = float(np.max(np.abs(audio_48k_float32)))
print(f"Max Abs AFTER gain: {max_abs:.2f}")

write( RECORDED_FILENAME, SAMPLE_RATE, audio_48k_float32 )
