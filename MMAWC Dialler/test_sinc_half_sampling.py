import numpy as np
from packaging.tags import platform_tags
from scipy.signal import fftconvolve
from scipy.io.wavfile import read
import matplotlib.pyplot as plt

def setup_figure_3_axes_3_lines(line_0_label, line_1_label, line_2_label):

    plt.ion()

    fig_, ax_ = plt.subplots(3, 1)

    line_0_ = ax_[0].stem(
        [0], [0],
        linefmt="b-",
        markerfmt="bo",
        basefmt="k-",
        label=line_0_label
    )

    line_1_ = ax_[1].stem(
        [0], [0],
        linefmt="r-",
        markerfmt="ro",
        basefmt="k-",
        label=line_1_label
    )

    line_2_ = ax_[2].stem(
        [0], [0],
        linefmt="g-",
        markerfmt="go",
        basefmt="k-",
        label=line_2_label
    )

    line_0_.markerline.set_markersize(5)
    line_1_.markerline.set_markersize(5)
    line_2_.markerline.set_markersize(5)

    ax_[0].grid(True)
    ax_[1].grid(True)
    ax_[2].grid(True)

    ax_[0].legend(loc="upper right")
    ax_[1].legend(loc="upper right")
    ax_[2].legend(loc="upper right")

    fig_.canvas.mpl_connect("key_press_event", on_press)

    plt.tight_layout()
    plt.show(block=False)

    plt.pause(0.1)

    return fig_, ax_, line_0_, line_1_, line_2_

def update_figure_2_axes_2_lines(fig, ax, l0, l1, l2, d0, d1, d2):

    row_0_x_max = len(d0)
    row_0_x = np.arange(row_0_x_max)

    row_1_x_max = len(d1)
    row_1_x = np.arange(row_1_x_max)

    row_2_x_max = len(d2)
    row_2_x = np.arange(row_2_x_max)

    # Update circular markers
    l0.markerline.set_data(row_0_x, d0)
    l1.markerline.set_data(row_1_x, d1)
    l2.markerline.set_data(row_2_x, d2)

    # Update vertical sticks
    segments_0 = np.stack(
        (
            np.column_stack((row_0_x, np.zeros_like(d0))),
            np.column_stack((row_0_x, d0))
        ),
        axis=1
    )

    segments_1 = np.stack(
        (
            np.column_stack((row_1_x, np.zeros_like(d1))),
            np.column_stack((row_1_x, d1))
        ),
        axis=1
    )

    segments_2 = np.stack(
        (
            np.column_stack((row_2_x, np.zeros_like(d2))),
            np.column_stack((row_2_x, d2))
        ),
        axis=1
    )

    l0.stemlines.set_segments(segments_0)
    l1.stemlines.set_segments(segments_1)
    l2.stemlines.set_segments(segments_2)

    # Set axis limits
    ax[0].set_xlim(0, max(1, row_0_x_max))
    ax[0].set_ylim(-1.0, 1.0)

    ax[1].set_xlim(0, max(1, row_1_x_max))
    ax[1].set_ylim(-1.0, 1.0)

    ax[2].set_xlim(0, max(1, row_2_x_max))
    ax[2].set_ylim(-1.0, 1.0)

    fig.canvas.draw_idle()

    plt.pause(0.01)

def on_press(event):

    global key_has_not_been_pressed

    if event.key == ' ':

        key_has_not_been_pressed = False

    elif event.key == 'q':

        plt.close(fig)

        plt.ioff()

        exit()

    else:

        pass

    return


def half_sample_shift(audio, num_taps=33):

    # Symmetric tap positions
    n = np.arange(num_taps) - (num_taps - 1) // 2

    # Half-sample interpolation
    h = np.sinc(n - 0.5)

    # Apply Hamming window
    h *= np.hamming(num_taps)

    # Normalise DC gain
    h /= np.sum(h)

    # Apply FIR filter
    filtered = fftconvolve(audio, h, mode="full")

    # Remove integer filter delay
    delay = (num_taps - 1) // 2

    shifted = filtered[delay:delay + len(audio)]

    return shifted.astype(np.float32)

FREQ = 1_000
PERIOD = 1 / FREQ
SAMPLE_RATE = 32_000
CYCLES = 4
SAMPLES_PER_CYCLE = SAMPLE_RATE / FREQ
TOTAL_SAMPLES = CYCLES * SAMPLES_PER_CYCLE

t = (np.arange(TOTAL_SAMPLES) / SAMPLES_PER_CYCLE) * PERIOD
f = FREQ
PI = np.pi

orig_sine_wave = np.sin(2.0 * PI * f * t )

key_has_not_been_pressed = True

# fig, ax, l0, l1, l2 = setup_figure_3_axes_3_lines("sinc-ed", "aew_audio_ref", "abs diff")

fig, ax, l0, l1, l2 = setup_figure_3_axes_3_lines("sinc-ed", "aew_audio_ref", "abs diff")

# Create the filename and fullpath to the next .WAV file of aew samples
# aew_audio_filename = f"../Master/Recordings/PLEASE_press_one_on_your_key_pad/PLEASE_0.wav"

# Load the sampling rate and audio samples for the next each .WAV file
# next_sample_rate, aew_audio_ref = read(aew_audio_filename)

shifted_audio = half_sample_shift(orig_sine_wave)

d0 = shifted_audio
d1 = orig_sine_wave
d2 = np.abs(shifted_audio - orig_sine_wave)

update_figure_2_axes_2_lines(fig, ax, l0, l1, l2, d0, d1, d2)

while key_has_not_been_pressed:

    plt.pause(0.01)

key_has_not_been_pressed = True


