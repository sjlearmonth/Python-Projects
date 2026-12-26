import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from scipy.io import wavfile
from matplotlib.widgets import SpanSelector

matplotlib.use("MacOSX")

# Read the two WAV files
fer_sample_rate, fer_audio = wavfile.read(
    "Master/resources/full_dialogues/free_entries_remaining/FREE_ENTRIES_REMAINING_TRIM.wav")
mer_sample_rate, mer_audio = wavfile.read(
    "Master/resources/full_dialogues/max_entries_reached/MAX_ENTRIES_REACHED_TRIM.wav")
mer_audio = mer_audio[:, 0]
fer_audio = fer_audio[:len(mer_audio), 0]

time_0 = np.arange(len(fer_audio)) / fer_sample_rate
time_1 = np.arange(len(mer_audio)) / mer_sample_rate

# ---------------------------------------------------------
# Create the figure and two subplots
# ---------------------------------------------------------

fig, (ax_0, ax_1) = plt.subplots(
    nrows=2,
    ncols=1,
    figsize=(12, 6),
    dpi=100,
    sharex=True
)

ax_0.plot(time_0, fer_audio, color="blue")
ax_1.plot(time_1, mer_audio, color="blue")

ax_0.set_ylabel("Amplitude")
ax_1.set_ylabel("Amplitude")

ax_1.set_xlabel("Time (seconds)")

ax_0.grid(True)
ax_1.grid(True)

# ---------------------------------------------------------
# Initial speech extract region parameters
# ---------------------------------------------------------

se_width = 0.25
se_gap = 1.80

se_0_start = 0.8

se_1_start = se_0_start + se_width + se_gap

se_2_start = se_1_start + se_width + se_gap

# ---------------------------------------------------------
# Function to create two synchronised regions
# ---------------------------------------------------------

def create_linked_regions(
        ax_0, ax_1, start, width, label, colour):

    spans = []

    region_texts = []

    # Create a text object on each subplot

    for ax in (ax_0, ax_1):

        region_text = ax.text(
            start + width / 2,
            1.02,
            "",
            transform=ax.get_xaxis_transform(),
            ha="center",
            va="bottom",
            fontsize=9
        )

        region_texts.append(region_text)

    # -----------------------------------------------------
    # Callback function for moving and resizing regions
    # -----------------------------------------------------

    def on_select(xmin: float, xmax: float) -> None:

        region_start = xmin

        region_width = xmax - xmin

        # Synchronise the two SpanSelector objects

        for span in spans:

            if span.extents != (xmin, xmax):

                span.extents = (xmin, xmax)

        # Update the annotations on both subplots

        for region_text in region_texts:

            region_text.set_text(
                f"{label}\n"
                f"Start: {region_start:.6f}\n"
                f"Width: {region_width:.6f}"
            )

            region_text.set_x(
                region_start + region_width / 2
            )

        # Request a redraw of the figure

        fig.canvas.draw_idle()

    # -----------------------------------------------------
    # Create a SpanSelector on each subplot
    # -----------------------------------------------------

    for ax in (ax_0, ax_1):

        span = SpanSelector(
            ax,
            on_select,
            direction="horizontal",
            useblit=False,
            props=dict(
                facecolor=colour,
                alpha=0.4
            ),
            interactive=True,
            drag_from_anywhere=True,
            ignore_event_outside=True,
            onmove_callback=on_select
        )

        spans.append(span)

    # Initialise the region positions and annotations

    on_select(start, start + width)

    return spans


# ---------------------------------------------------------
# Create the three pairs of synchronised regions
# ---------------------------------------------------------

spans_se_0 = create_linked_regions(
    ax_0,
    ax_1,
    se_0_start,
    se_width,
    "SE_0",
    "yellow"
)

spans_se_1 = create_linked_regions(
    ax_0,
    ax_1,
    se_1_start,
    se_width,
    "SE_1",
    "green"
)

spans_se_2 = create_linked_regions(
    ax_0,
    ax_1,
    se_2_start,
    se_width,
    "SE_2",
    "red"
)


# ---------------------------------------------------------
# Adjust the subplot positions and spacing
# ---------------------------------------------------------

fig.subplots_adjust(
    left=0.07,
    right=0.97,
    top=0.88,
    bottom=0.08,
    hspace=0.45
)


# ---------------------------------------------------------
# Display the interactive figure
# ---------------------------------------------------------

plt.show(block=True)

# ---------------------------------------------------------
# Retrieve the final region start and end positions
# ---------------------------------------------------------

se_0_start, se_0_end = spans_se_0[0].extents

se_1_start, se_1_end = spans_se_1[0].extents

se_2_start, se_2_end = spans_se_2[0].extents

# ---------------------------------------------------------
# Compute the final region widths
# ---------------------------------------------------------

se_0_width = se_0_end - se_0_start

se_1_width = se_1_end - se_1_start

se_2_width = se_2_end - se_2_start

# ---------------------------------------------------------
# Create the final regions list
# ---------------------------------------------------------

regions = [
    (se_2_start, se_2_width, ""),
    (se_1_start, se_1_width, "SE_1"),
    (se_0_start, se_0_width, "SE_0")
]

# ---------------------------------------------------------
# Save the region parameters to a tab-separated text file
# ---------------------------------------------------------

with open("Master/resources/detectable_call_events/regions.txt", "w", encoding="utf-8") as f:

    for start, width, label in regions:

        f.write(f"{start:.6f}\t{width:.6f}\t{label}\n")

# ---------------------------------------------------------
# Print the final region parameters
# ---------------------------------------------------------

print("Final region parameters:\n")

for start, width, label in regions:

    print(
        f"Start: {start:.6f}\t"
        f"Width: {width:.6f}\t"
        f"Label: {label}"
    )
