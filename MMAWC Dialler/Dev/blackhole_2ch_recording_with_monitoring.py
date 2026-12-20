import sounddevice as sd
import numpy as np
import threading
import matplotlib.pyplot as plt

# SAMPLE_RATE = 48_000
SAMPLE_RATE = 44_100
BLOCK_SIZE = 4_800
BLACKHOLE_DEVICE = "BlackHole 2ch"

recording_finished = threading.Event()

audio_data = np.zeros((BLOCK_SIZE, 2), dtype=np.float32)

def audio_callback(indata, frames, time, status):

    if status:
        print(status)

    print(indata.shape)

    # Copy the incoming audio samples
    audio_data[:, :] = indata * 5

    # Calculate peak amplitude for each channel
    peak = np.max(np.abs(indata), axis=0)

    print(f"Peak Left:  {peak[0]:.3f}")
    print(f"Peak Right: {peak[1]:.3f}")

    raise sd.CallbackStop


with sd.InputStream(
    samplerate=SAMPLE_RATE,
    blocksize=BLOCK_SIZE,
    channels=2,
    dtype="float32",
    device=BLACKHOLE_DEVICE,
    callback=audio_callback,
    finished_callback=recording_finished.set
):
    recording_finished.wait()


print("Recording from BlackHole 2ch finished.")

# Generate time axis in milliseconds
time_ms = 1000 * np.arange(BLOCK_SIZE) / SAMPLE_RATE

# Create two vertically stacked graphs
fig, (ax1, ax2) = plt.subplots(
    2, 1,
    figsize=(6, 3),
    sharex=True,
    sharey=True
)

# Left channel
ax1.plot(time_ms, audio_data[:, 0], color="blue")
ax1.set_title("Left Channel")
ax1.set_ylabel("Amplitude")
ax1.set_ylim(-1, 1)
ax1.grid(True)

# Right channel
ax2.plot(time_ms, audio_data[:, 1], color="red")
ax2.set_title("Right Channel")
ax2.set_ylabel("Amplitude")
ax2.set_xlabel("Time (ms)")
ax2.set_ylim(-1, 1)
ax2.grid(True)

fig.suptitle("BlackHole 2ch Audio Recording")

plt.tight_layout()
plt.show()