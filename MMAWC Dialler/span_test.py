import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from matplotlib.widgets import SpanSelector
import matplotlib
matplotlib.use("MacOSX")

fer_sample_rate, fer_audio = wavfile.read(
    "Master/resources/full_dialogues/free_entries_remaining/FREE_ENTRIES_REMAINING_TRIM.wav")
mer_sample_rate, mer_audio = wavfile.read(
    "Master/resources/full_dialogues/max_entries_reached/MAX_ENTRIES_REACHED_TRIM.wav")
mer_audio = mer_audio[:, 0]
fer_audio = fer_audio[:len(mer_audio), 0]

time = np.arange(len(fer_audio)) / fer_sample_rate

fig, ax = plt.subplots(
    nrows=2,
    ncols=1,
    figsize=(14, 9),
    sharex=True
)
# fig, ax = plt.subplots(figsize=(12, 5))

ax[0].plot(time, fer_audio)

ax[0].set_xlabel("Time (seconds)")
ax[0].set_ylabel("Amplitude")
ax[0].grid(True)

se_width = 0.25
se_gap = 1.80

se_0_start = 0.8
se_1_start = se_0_start + se_width + se_gap
se_2_start = se_1_start + se_width + se_gap

def on_select_0(xmin: float, xmax: float) -> None:

        start = xmin
        width = xmax - xmin

        text_0.set_text(
            f"SE_0\n"
            f"Start: {start:.3f}\n"
            f"Width: {width:.3f}"
        )

        text_0.set_x(start + width / 2)

        fig.canvas.draw_idle()

        return

def on_select_1(xmin: float, xmax: float) -> None:

    start = xmin
    width = xmax - xmin

    text_1.set_text(
        f"SE_1\n"
        f"Start: {start:.3f}\n"
        f"Width: {width:.3f}"
    )

    text_1.set_x(start + width / 2)

    fig.canvas.draw_idle()

    return


def on_select_2(xmin: float, xmax: float) -> None:

    start = xmin
    width = xmax - xmin

    text_2.set_text(
        f"SE_2\n"
        f"Start: {start:.3f}\n"
        f"Width: {width:.3f}"
    )

    text_2.set_x(start + width / 2)

    fig.canvas.draw_idle()

    return

span_0 = SpanSelector(
    ax,
    on_select_0,
    direction="horizontal",
    useblit=False,
    props=dict(facecolor="yellow", alpha=0.4),
    interactive=True,
    drag_from_anywhere=True,
    ignore_event_outside=True,
    onmove_callback=on_select_0
)

span_1 = SpanSelector(
    ax,
    on_select_0,
    direction="horizontal",
    useblit=False,
    props=dict(facecolor="yellow", alpha=0.4),
    interactive=True,
    drag_from_anywhere=True,
    ignore_event_outside=True,
    onmove_callback=on_select_1
)

span_2 = SpanSelector(
    ax,
    on_select_0,
    direction="horizontal",
    useblit=False,
    props=dict(facecolor="yellow", alpha=0.4),
    interactive=True,
    drag_from_anywhere=True,
    ignore_event_outside=True,
    onmove_callback=on_select_2
)

# Initialize the three regions

span_0.extents = (se_0_start, se_0_start + se_width)

span_1.extents = (se_1_start, se_1_start + se_width)

span_2.extents = (se_2_start, se_2_start + se_width)

text_0 = ax.text(
    se_0_start + se_width / 2,
    1.02,
    "",
    transform=ax.get_xaxis_transform(),
    ha="center",
    va="bottom",
    fontsize=9
)

text_1 = ax.text(
    se_1_start + se_width / 2,
    1.02,
    "",
    transform=ax.get_xaxis_transform(),
    ha="center",
    va="bottom",
    fontsize=9
)

text_2 = ax.text(
    se_2_start + se_width / 2,
    1.02,
    "",
    transform=ax.get_xaxis_transform(),
    ha="center",
    va="bottom",
    fontsize=9
)

on_select_0(*span_0.extents)
on_select_1(*span_1.extents)
on_select_2(*span_2.extents)

fig.subplots_adjust(top=0.80)

plt.show()


