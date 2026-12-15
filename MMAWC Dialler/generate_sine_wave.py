from scipy.io.wavfile import  write
import numpy as np
from scipy.signal import lfilter, firwin
import matplotlib.pyplot as plt

FREQ = 1_000
PERIOD = 1 / FREQ
SAMPLE_RATE = 64_000
CYCLES = 4
SAMPLES_PER_CYCLE = SAMPLE_RATE / FREQ
TOTAL_SAMPLES = CYCLES * SAMPLES_PER_CYCLE

t = (np.arange(TOTAL_SAMPLES) / SAMPLES_PER_CYCLE) * PERIOD
f = FREQ
PI = np.pi

NUM_TAPS = 127
GROUP_DELAY = int((NUM_TAPS - 1) / 2)
CUTOFF = 10_000

fir_coeffs = firwin(
    NUM_TAPS,
    CUTOFF,
    fs=SAMPLE_RATE
).astype(np.float32)

filter_state = np.zeros(NUM_TAPS - 1, dtype=np.float32)

denom_coeffs = np.array([1.0], dtype=np.float32)

fig, ax = plt.subplots(3, 1)

x = np.linspace(t[0], t[-1], int(TOTAL_SAMPLES) )

# Create original sine wave
orig_sine_wave = np.sin(2.0 * PI * f * t )
write("orig_sine_wave.wav", SAMPLE_RATE, orig_sine_wave)

# Plot it
ax[0].plot(x, orig_sine_wave, color="blue")

# Create filtered sine wave
# noinspection PyTypeChecker
osw_filtered, filter_state = lfilter(
    fir_coeffs,
    denom_coeffs,
    orig_sine_wave[::-1],
    axis=0,
    zi=filter_state
)

# Plot it
oswf_reversed = osw_filtered[::-1]
ax[1].plot(x[:-(GROUP_DELAY-1)], oswf_reversed[:-(GROUP_DELAY-1)], color="blue")
ax[1].plot(x[-GROUP_DELAY:], oswf_reversed[-GROUP_DELAY:], color="red")

oswf_transient_removed = osw_filtered[GROUP_DELAY:]
oswftr_reversed = oswf_transient_removed[::-1]

# Create final sine wave
final_sine_wave = np.concatenate(
    (np.zeros(GROUP_DELAY, dtype=np.float32),oswftr_reversed), dtype=np.float32)

oswftr_reversed = oswf_transient_removed[::-1]

# Plot it
ax[2].plot(x, final_sine_wave, color="blue")

plt.tight_layout()
plt.show()

ax[0].grid(True)
ax[1].grid(True)
ax[2].grid(True)


# filtered_cleaned = filtered_sinewave[NUM_TAPS:]

# write("filtered_cleaned.wav", SAMPLE_RATE, filtered_cleaned)

# FREQ_02 = 1700
# FREQ_03 = 1945
#
# f = FREQ_02
# signal_02 = np.sin(2.0 * PI * f * t )
#
# f = FREQ_03
# signal_03 = np.sin(2.0 * PI * f * t )
# signal = (signal_01 + signal_02 + signal_03)  * np.float32(0.25)
