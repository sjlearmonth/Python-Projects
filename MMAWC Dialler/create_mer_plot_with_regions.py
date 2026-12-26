import matplotlib.pyplot as plt
import matplotlib
from scipy.io import wavfile
import numpy as np
from matplotlib.widgets import SpanSelector

def on_select(xmin, xmax):

    start = xmin
    width = xmax - xmin

    print(f"Start: {start:.6f}")
    print(f"Width: {width:.6f}")
    print(f"End:   {xmax:.6f}")
    print()

matplotlib.use("MacOSX")

fer_sample_rate, fer_audio = wavfile.read(
    "Master/resources/full_dialogues/free_entries_remaining/FREE_ENTRIES_REMAINING_TRIM.wav")

mer_sample_rate, mer_audio = wavfile.read(
    "Master/resources/full_dialogues/max_entries_reached/MAX_ENTRIES_REACHED_TRIM.wav")

mer_audio = mer_audio[:, 0]
fer_audio = fer_audio[:len(mer_audio), 0]
t = np.arange(len(fer_audio)) / fer_sample_rate

se_gap = 1.8
se_width = 0.25
se_0_start = 0.8
se_1_start = se_0_start + se_width + se_gap
se_2_start = se_1_start + se_width + se_gap

fig, ax = plt.subplots(2, 1)
ax[0].plot(t, fer_audio, color="blue")
ax[1].plot(t, mer_audio, color="green")

# Plot speech extract 0
ax[0].axvspan(
    se_0_start,
    se_0_start + se_width,
    color="red",
    alpha=0.6
)

ax[1].axvspan(
    se_0_start,
    se_0_start + se_width,
    color="red",
    alpha=0.6
)

# Plot speech extract 1
ax[0].axvspan(
    se_1_start,
    se_1_start + se_width,
    color="red",
    alpha=0.6
)

ax[1].axvspan(
    se_1_start,
    se_1_start + se_width,
    color="red",
    alpha=0.6
)

# Plot speech extract 2
ax[0].axvspan(
    se_2_start,
    se_2_start + se_width,
    color="red",
    alpha=0.6
)

ax[1].axvspan(
    se_2_start,
    se_2_start + se_width,
    color="red",
    alpha=0.6
)

ax[0].grid()
ax[1].grid()
plt.show(block=True)

span = SpanSelector(
    ax[0],
    on_select,
    direction="horizontal",
    useblit=True,
    props=dict(facecolor="yellow", alpha=0.4),
    interactive=True,
    drag_from_anywhere=True
)

# Set the initial selected region
span.extents = (0.8, 1.05)

