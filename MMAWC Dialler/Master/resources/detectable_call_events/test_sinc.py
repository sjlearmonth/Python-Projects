import numpy as np
from scipy.signal import fftconvolve
import matplotlib.pyplot as plt

def compute_fract_sinc_ip(audio_in_, frct_shft_):
    """
    Compute the fractional sinc interpolation of
    the input NumPy 1d array of audio samples.
    :param audio_in_:
    :param frct_shft_:
    :return: audio_out_
    """

    NUM_OF_FILTER_TAPS_ = 33

    delay = (NUM_OF_FILTER_TAPS_ - 1) // 2

    # Symmetric filter positions
    n = np.arange(NUM_OF_FILTER_TAPS_) - delay

    # Fractional advance: y[k] ≈ x[k + fractional_offset]
    h = np.sinc(n + frct_shft_)

    # Apply Hamming window
    h *= np.hamming(NUM_OF_FILTER_TAPS_)

    # Normalize DC gain
    h /= np.sum(h)

    # Convolve input with interpolation filter
    filtered = fftconvolve(audio_in_, h, mode="full")

    # Remove integer filter delay
    audio_out_ = filtered[delay:delay + len(audio_in_)]

    return audio_out_.astype(np.float32)


SAMPLES_PER_CYCLE = 16

NUMBER_OF_CYCLES = 4

samples = np.arange(NUMBER_OF_CYCLES * SAMPLES_PER_CYCLE)

samples_5 = np.arange(NUMBER_OF_CYCLES * SAMPLES_PER_CYCLE) + 0.5

test_audio_in = np.sin(2 * np.pi * samples / SAMPLES_PER_CYCLE)

print(test_audio_in.shape)

prev_audio_in = np.sin(2 * np.pi * np.arange(-16, 0) / SAMPLES_PER_CYCLE)

print(prev_audio_in.shape)

next_audio_in = np.sin(2 * np.pi * np.arange(NUMBER_OF_CYCLES * SAMPLES_PER_CYCLE + 16) /
                       SAMPLES_PER_CYCLE)
next_audio_in = next_audio_in[-16:]

print(next_audio_in.shape)

ext_test_audio_in = np.concatenate((
    prev_audio_in,
    test_audio_in,
    next_audio_in
))

print(ext_test_audio_in.shape)

test_audio_out = compute_fract_sinc_ip(ext_test_audio_in, 0.5)

test_audio_out = test_audio_out[16:-16]



plt.plot(test_audio_in, "b-")

plt.plot(samples, test_audio_in,
         color="blue",
         marker="o",
         linestyle="None",
         markersize=5,
         label="test audio in")

plt.stem(samples_5, test_audio_out,
         linefmt="r-", markerfmt="ro", basefmt=" ",
         label="test audio out")


plt.xlabel("Sample index")
plt.ylabel("Amplitude")
plt.title("Superimposed sinusoids")
plt.legend()
plt.grid(True)
plt.show()



# plt.stem(samples, test_audio_in,
#          linefmt="b-", markerfmt="bo", basefmt=" ",
#          label="test audio in")

# plt.plot(test_audio_in, "b-", test_audio_out, "r-")
#
# plt.xlabel("Sample index")
# plt.ylabel("Amplitude")
# plt.title("Superimposed sine waves")
# plt.grid(True)
#
# plt.show()

#
# plt.stem(test_audio_in)
#
# plt.xlabel("Sample index")
# plt.ylabel("Amplitude")
# plt.title("sin(x)")
# plt.grid(True)
#
# plt.show()
#


