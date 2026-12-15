# import sys, time
import matplotlib.pyplot as plt
from matplotlib.lines import lineStyles
# sys.path.append("/Users/StephenLearmonth/Personal/MMAWC - Dialler/Master")
# from tools import *
import numpy as np
import numpy.typing as npt
from typing import TypedDict
from scipy.io.wavfile import read, write
from scipy.signal import lfilter, firwin
import inspect
from pathlib import Path

# Define the sampling rate used when recording the live call audio
LIVE_CALL_SAMPLE_RATE = 48_000

# Define the sampling rate used after decimating the live call audio
# to 8KHz
AEW_DET_SAMPLE_RATE = 8_000

# Define the down-sampling rate
DOWN = int( LIVE_CALL_SAMPLE_RATE / AEW_DET_SAMPLE_RATE )

# Define the up-sampling rate
UP = 1

# Define the constants for the low-pass linear-phase response
# FIR filter
NUM_TAPS = 127
CUTOFF = 3_600
GROUP_DELAY = int( ( NUM_TAPS - 1 ) / 2 )

# Define the number of samples to skip before selecting the next aew
# sample to compare against the corresponding sample in the live call
# audio
SKIP_STEP = 20

# Define the minimum number of blocks of samples in the aew to be
# compared against the contents in the live history buffer
BLOCKS_PER_AEW = 5

# Define the full pathname to the .AWV file where the recorded live call
# audio is located
LIVE_CALL_AUDIO_FILENAME = "../Master/resources/full_dialogues/free_entries_remaining/COMPLETE_FREE_PHONE_CALL_ENTRY_RECORDING_48KHz_stereo_float32.wav"

# Define the class to define the configuration to listen for
# and detect an action event word in the live call audio
class ActionEventWord(TypedDict):
    action_event: str
    aew_is_detected: bool
    aew_audio_refs: list[npt.NDArray[np.float32]]

# Define the class to hold all the actionable detectable
# words in the live call competition audio dialogue
class LiveCallDialogue(TypedDict):
    action_event_words: list[ActionEventWord]
    live_history_buffer: npt.NDArray[np.float32]
    aew_detection_buffer: npt.NDArray[np.float32]
    initial_blocks_loaded: bool
    live_block_count: int
    filter_state: npt.NDArray[np.float32]
    filter_start: bool

def setup_figure_3_axes_3_lines(line_0_label, line_1_label, line_2_label):

    plt.ion()

    fig, ax = plt.subplots(3, 1)

    line_0, = ax[0].plot([], [], color="blue",  label=f"{line_0_label}")
    line_1, = ax[1].plot([], [], color="red",   label=f"{line_1_label}")
    line_2, = ax[2].plot([], [], color="green", label=f"{line_1_label}")

    ax[0].grid(True)
    ax[1].grid(True)
    ax[2].grid(True)

    ax[0].legend(loc="upper right")
    ax[1].legend(loc="upper right")
    ax[2].legend(loc="upper right")

    fig.canvas.mpl_connect("key_press_event", on_press)

    plt.tight_layout()
    plt.show(block=False)

    plt.pause(0.1)

    return fig, ax, line_0, line_1, line_2

def update_figure_3_axes_3_lines(fig, ax, l0, l1, l2, d0, d1, d2):

    row_0_x_max = len(d0)
    row_0_x = np.arange(row_0_x_max)

    row_1_x_max = len(d1)
    row_1_x = np.arange(row_1_x_max)

    row_2_x_max = len(d2)
    row_2_x = np.arange(row_2_x_max)

    l0.set_data(row_0_x, d0)
    l1.set_data(row_1_x, d1)
    l2.set_data(row_2_x, d2)

    ax[0].set_xlim(0, row_0_x_max)
    ax[0].set_ylim(-1.00, +1.0)

    ax[1].set_xlim(0, row_1_x_max)
    ax[1].set_ylim(-1.00, +1.0)

    ax[2].set_xlim(0, row_2_x_max)
    ax[2].set_ylim(-1.00, +1.0)

    fig.canvas.draw_idle()

    plt.grid(True)

    plt.pause(0.01)

    ax[0].relim()
    ax[0].autoscale_view(scalex=True, scaley=False)

    ax[1].relim()
    ax[1].autoscale_view(scalex=True, scaley=False)

    ax[2].relim()
    ax[2].autoscale_view(scalex=True, scaley=False)

    return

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

def check_for_detection(aew_audio_array, det_cand_array):

    aew_is_detected = None

    THRESHOLD = np.float32(1e-3)

    # Check if the detection candidate array is all zeros meaning there
    # can never be an AEW in the live call audio
    if np.all(np.abs(det_cand_array < 0.1)):

        aew_is_detected = False

    else:

        # Select indices where both arrays contain positive values
        pos_mask = (aew_audio_array > 0) & (det_cand_array > 0)
        neg_mask = (aew_audio_array < 0) & (det_cand_array < 0)

        # Compute the division between corresponding element values
        pos_div_results = aew_audio_array[pos_mask] / det_cand_array[pos_mask]

        # Compute difference between consecutive positive division results
        pos_diff_results = -np.diff(pos_div_results)
        pos_diff_results[pos_diff_results == 0] = 0.0


        # Compute the division between corresponding element values
        neg_div_results = aew_audio_array[neg_mask] / det_cand_array[neg_mask]

        # Compute difference between consecutive positive division results
        neg_diff_results = -np.diff(neg_div_results)
        neg_diff_results[neg_diff_results == 0] = 0.0

        if np.all(pos_diff_results < THRESHOLD) and (np.all(neg_diff_results < THRESHOLD)):

            aew_is_detected = True

        else:

            aew_is_detected = False


    return aew_is_detected

def audio_callback(indata, frames, time_info, status):

    global dialogues

    global aew_is_detected, aew_is_not_detected, live_history_buffer_is_ready

    global key_has_not_been_pressed

    dialogue_index = 0; aew_index = 0

    subsequent_block_loaded = False

    # Get the next dialogue
    dialogue = dialogues[dialogue_index]

    initial_blocks_loaded = dialogue["initial_blocks_loaded"]

    # Get the list of aew audio sample references
    aew_audio_refs = dialogue["action_event_words"][aew_index]["aew_audio_refs"]

    # Fetch filter buffer
    live_history_buffer = dialogue["live_history_buffer"]

    # Fetch aew detection buffer
    aew_detection_buffer = dialogues[dialogue_index]["aew_detection_buffer"]

    live_history_buffer_is_ready = False

    # Append next block of live call audio samples to live
    # history buffer
    live_history_buffer = np.concatenate((live_history_buffer, indata[:, 0]),
                                         dtype=np.float32)

    # Does the live history buffer contain enough live call
    # blocks (7 blocks) to load to start filtering?
    if len(live_history_buffer) == (BLOCKS_PER_AEW + 2) * live_block_size:

        # Yes, copy the live history buffer for filtering
        filter_input = live_history_buffer.copy()

        # Empty the live history buffer ready for the next block
        dialogues[dialogue_index]["live_history_buffer"] = np.array([], dtype=np.float32)

        # Indicate that the initial load has been completed
        initial_blocks_loaded = True

        dialogues[dialogue_index]["initial_blocks_loaded"] = initial_blocks_loaded

    # No, does the live history buffer contain the next block and the
    # initial load has taken place?
    elif len(live_history_buffer) == live_block_size and initial_blocks_loaded:

        # Prepend the group delay samples to the live history buffer for filtering
        filter_input = live_history_buffer.copy()

        # Empty the live history buffer
        dialogues[dialogue_index]["live_history_buffer"] = np.array([])

        # Indicate that a subsequent load has been completed
        subsequent_block_loaded = True

    if initial_blocks_loaded or subsequent_block_loaded:

        live_history_buffer_is_ready = True

    # No, so save the live history buffer to continue building for the
    # initial load
    else:

        dialogues[dialogue_index]["live_history_buffer"] = live_history_buffer

    # Is live history buffer ready to be filtered?
    if live_history_buffer_is_ready:

        filter_output, filter_state = lfilter(
            fir_coeffs,
            denom_coeffs,
            filter_input,
            axis=0,
            zi=dialogues[dialogue_index]["filter_state"]
        )

        dialogues[dialogue_index]["filter_state"] = filter_state

        if dialogues[dialogue_index]["filter_start"]:

            filtered_output = filter_output[NUM_TAPS - 1:]

            dialogues[dialogue_index]["filter_start"] = False

        else:

            filtered_output = filter_output

        filtered_output_ds = filtered_output[::DOWN]

        dialogues[dialogue_index]["filter_state"] = filter_state

        subsequent_block_not_loaded = not subsequent_block_loaded

        # Is this filter output from the initial live call blocks
        if initial_blocks_loaded and subsequent_block_not_loaded:

            # Yes, so select only the latest filtered and down-sampled
            # blocks (6 blocks) for aew detection
            aew_detection_buffer = filtered_output_ds[-( ( BLOCKS_PER_AEW + 1 ) * aew_block_size ): ]

        # No, so append next subsequent block to aew detection buffer
        elif initial_blocks_loaded and subsequent_block_loaded:

            # Remove oldest block from aew detection buffer to make room for
            # the next subsequent block
            aew_detection_buffer = aew_detection_buffer[aew_block_size:]

            # Append filter output to previous filtered blocks
            aew_detection_buffer = np.concatenate((aew_detection_buffer, filtered_output_ds), dtype=np.float32)

        else:

            pass

        # Update the aew detection buffer
        dialogues[dialogue_index]["aew_detection_buffer"] = aew_detection_buffer

        # Loop until live history buffer needs to be refilled
        while live_history_buffer_is_ready and aew_is_not_detected:

            if debug_0_is_on:

                abs_arrays = [np.empty(0, dtype=np.float32) for _ in range(NUM_OF_OFFSETS)]

            # Get the next detection candidate
            next_det_cand = aew_detection_buffer[:aew_audio_length].copy()

            # Loop until through all offset aew audio references
            offset_index = 0
            offset_refs_remaining = True

            while aew_is_not_detected and offset_refs_remaining:

                # Get the next aew audio reference
                next_aew_audio_ref = aew_audio_refs[offset_index].copy()

                if debug_0_is_on:

                    abs_arrays[offset_index] = np.abs(next_aew_audio_ref - next_det_cand)

                # Check for successful detection with or without scaling
                aew_is_detected = check_for_detection(next_aew_audio_ref, next_det_cand)

                aew_is_not_detected = not aew_is_detected

                # Has the aew been detected?
                if aew_is_not_detected:

                    # No, so try the next aew audio reference
                    offset_index += 1

                    # Have all aew audio references been checked?
                    if offset_index > NUM_OF_OFFSETS - 1:

                        # Yes, so exit while-loop
                        offset_refs_remaining = False

                    # No, so loop again
                    else:

                        pass

                # yes, so exit while-loop:
                else:

                    pass

            ######################################################
            #       DEBUG START
            ######################################################

            if debug_0_is_on:

                lbc = dialogues[dialogue_index]["live_block_count"]

                low_10 = aew_audio_length - 1
                high_10 = low_10 + 50

                low_11 = aew_audio_length - 1
                high_11 = (BLOCKS_PER_AEW + 1) * aew_block_size - 50

                # if (lbc == 10 and low_10 < len(aew_detection_buffer) < high_10):

                if ((lbc == 15 and low_10 < len(aew_detection_buffer) < high_10) \
                        or \
                    (lbc == 16   and low_11 < len(aew_detection_buffer) < high_11)):

                    data_0 = abs_arrays[0]

                    data_1 = next_det_cand

                    data_2 = aew_audio_refs[0]

                    update_figure_3_axes_3_lines(fig, ax, l0, l1, l2, data_0, data_1, data_2)

                    ax[0].text(
                        0.05, 0.95,
                        f"Live Block Count = {lbc}",
                        transform=ax[0].transAxes,
                        fontsize=12,
                        verticalalignment="top"
                    )

                    while key_has_not_been_pressed:

                        plt.pause(0.01)

                    key_has_not_been_pressed = True

            ######################################################
            #       DEBUG END
            ######################################################

            if aew_is_not_detected:

                aew_detection_buffer = aew_detection_buffer[1:]

                if len(aew_detection_buffer) < aew_audio_length:

                    live_history_buffer_is_ready = False

                else:

                    pass

            else:

                pass

    else:

        pass

    return

# Load the offset aew audio samples from their .WAV files
NUM_OF_OFFSETS = 6

# Define an empty list to hold the aew audio arrays
aew_audio_refs = [np.array([], dtype=np.float32) for _ in range(NUM_OF_OFFSETS)]

# Loop through the offset values to generate the NUM_OF_OFFSETS
# aew audio references and save them to .WAV files
next_filename = ""
for offset in range(NUM_OF_OFFSETS):

    # Create the filename and fullpath to the next .WAV file of aew samples
    next_filename = f"../Master/resources/PLEASE_press_one_on_your_key_pad/PLEASE_{offset}.wav"
    # next_filename = f"../Master/Recordings/THANKS_you_have_been_entered_into/THANKS_{offset}.wav"

    # Load the sampling rate and audio samples for the next each .WAV file
    next_sample_rate, next_aew_ref = read(next_filename)

    # Add the next aew audio referene samples to the list
    aew_audio_refs[offset] = next_aew_ref

# Create the duration in time of the aew audio references
aew_audio_time_duration = len(aew_audio_refs[0]) / AEW_DET_SAMPLE_RATE

# Compute the final block size
aew_audio_length = len(aew_audio_refs[0])

aew_block_size = int( aew_audio_length / BLOCKS_PER_AEW )

live_block_size = aew_block_size * DOWN

# Create the action event word object for the word to be
# detected when the caller is asked to PRESS 1 on your key pad
aew: ActionEventWord = {
    "action_event": "NEXT_AEW",
    "aew_is_detected": False,
    "aew_audio_refs": aew_audio_refs
}

# Create the call dialogue object heard when the caller still
# has free telephone competition entries
free_entries_remaining_dialogue: LiveCallDialogue = {
    "action_event_words": [aew],
    "live_history_buffer": np.array([], dtype=np.float32),
    "aew_detection_buffer": np.array([], dtype=np.float32),
    "initial_blocks_loaded": False,
    "live_block_count": 0,
    "filter_state": np.zeros(NUM_TAPS - 1 , dtype=np.float32),
    "filter_start": True,
}
# competition_dialogues: list[CallDialogue] = [free_entries_remaining_dialogue]
dialogues: list[LiveCallDialogue] = [free_entries_remaining_dialogue]

# Read the live call sample rate and the live call stereo audio data
# from the .WAV file
live_sample_rate, live_stereo_audio = read(LIVE_CALL_AUDIO_FILENAME)

# Define the start time in seconds from the start of the live call
# audio to where the aew "please" starts to be heard.
LIVE_CALL_AEW_TIME_START = np.float32(45.385)

# Define the number of samples in the Numpy array of live call audio
# samples from the start of the array to where the aew "please"
# starts to be heard.
LIVE_CALL_AEW_SAMPLE_START = int( LIVE_CALL_AEW_TIME_START * LIVE_CALL_SAMPLE_RATE )

# Define the time in seconds in the live call audio representing
# the duration of the aew "please".
LIVE_CALL_AEW_TIME_DURATION = aew_audio_time_duration

# Define the number of samples in the Numpy array of live call audio
# samples during which the aew "please" is heard.
LIVE_CALL_AEW_SAMPLE_DURATION = int( LIVE_CALL_AEW_TIME_DURATION * LIVE_CALL_SAMPLE_RATE )

# Define the number of samples from the start of the Numpy array
# where FIR filtering of live call audio samples will start.
LIVE_CALL_TEST_SAMPLE_START = LIVE_CALL_AEW_SAMPLE_START - LIVE_CALL_AEW_SAMPLE_DURATION * 8

# Define the number of samples from the start of the Numpy array
# where FIR filtering of live call audio samples will end.
LIVE_CALL_TEST_SAMPLE_END  = LIVE_CALL_AEW_SAMPLE_START + LIVE_CALL_AEW_SAMPLE_DURATION * 12

# Get the test portion of stereo live call audio samples
live_call_test_indata = live_stereo_audio[LIVE_CALL_TEST_SAMPLE_START :
                                           LIVE_CALL_TEST_SAMPLE_END,  :]

live_call_test_indata = live_stereo_audio

# Get the length of the live call test indata
live_call_test_indata_length = len(live_call_test_indata)

# Create FIR filter co-efficients
fir_coeffs = firwin(
    NUM_TAPS,
    CUTOFF,
    fs=LIVE_CALL_SAMPLE_RATE
).astype(np.float32)


# Create denominator co-efficient for FIR filter
denom_coeffs = np.array([1.0], dtype=np.float32 )

# Fetch the first live call block
test_indata = live_call_test_indata[0 : live_block_size, :]

# Fetch the live call block size
test_frames = test_indata.shape[0]

# Increment the block count
free_entries_remaining_dialogue["live_block_count"] = 1

# Set the flag to indicate that the AEW has not been detected
aew_is_detected = False

aew_is_not_detected = True

live_history_buffer_is_ready = False

# Set the flag to indicate that live audio samples are available
live_audio_is_available = True

# Setup the matplotlib.pyplot figure for testing
# Set the flag to indicate that a key has not been pressed
key_has_not_been_pressed = True
debug_0_is_on = False
if debug_0_is_on:

    fig, ax, l0, l1, l2 = setup_figure_3_axes_3_lines("abs_diff", "next_det", "aew_audio_ref")

else:

    pass

try:

    # Keep looping until the aew is detetecd or no more liave call audio is left
    while aew_is_not_detected and live_audio_is_available:

        audio_callback(
            test_indata,
            test_frames,
            None,
            None
        )

        # Create the flag to indicate the opposite of the current flag
        # indicating the readiness status of the live history buffer
        live_history_buffer_is_not_ready = not live_history_buffer_is_ready
        #
        # if not aew_is_not_detected:
        #
        #     aew_det_time = dialogues[0]["live_block_count"] * np.float32(0.26/5)
        #     print(f"AEW detected at: {aew_det_time:.3f}")

        # Is the aew still not detected and the live history buffer no longer ready?
        if aew_is_not_detected and live_history_buffer_is_not_ready:

            live_block_count = dialogues[0]["live_block_count"]

            block_start = live_block_count * live_block_size

            block_end = block_start + live_block_size

            if block_end < live_call_test_indata_length:

                live_block_count += 1

                dialogues[0]["live_block_count"] = live_block_count

                test_indata = live_call_test_indata[block_start : block_end, :]

                test_frames = len(test_indata[:, 0])

            else:

                live_audio_is_available = False

        else:

            pass

    if aew_is_not_detected:

        print()
        print("No Action Event Word detected in live call audio.")
        print()

    else:

        aew_found = Path(next_filename).stem.split("_")[0]
        aew_block_time_duration = ( aew_audio_time_duration / BLOCKS_PER_AEW )
        elpased_time_before_det = (dialogues[0]['live_block_count'] - (BLOCKS_PER_AEW + 1)) * aew_block_time_duration
        print()
        print(f"AEW \"{aew_found}\" has been detected {elpased_time_before_det:.3f}s "
              f"into the live call audio.")
        print()

finally:


    if debug_0_is_on:

        plt.close(fig)
        plt.ioff()

    print()
    print("End of testing")
    print()

# def half_sample_shift(audio, num_taps=33):
#
#     # Symmetric tap positions
#     n = np.arange(num_taps) - (num_taps - 1) // 2
#
#     # Half-sample interpolation
#     h = np.sinc(n - 0.5)
#
#     # Apply Hamming window
#     h *= np.hamming(num_taps)
#
#     # Normalise DC gain
#     h /= np.sum(h)
#
#     # Apply FIR filter
#     filtered = fftconvolve(audio, h, mode="full")
#
#     # Remove integer filter delay
#     delay = (num_taps - 1) // 2
#
#     shifted = filtered[delay:delay + len(audio)]
#
#     return shifted.astype(np.float32)


# if dialogues[dialogue_index]['live_block_count'] == 8:
#
#     fig, ax = plt.subplots(3, 1)
#
#     fig.canvas.mpl_connect("key_press_event", on_press)
#
#     line_0, = ax[0].plot([], [], color="blue",  label="fo_rev")
#     line_1, = ax[1].plot([], [], color="red",   label="aew_audio_refs[0]")
#     line_2, = ax[2].plot([], [], color="green", label="abs diff")
#
#     ax[0].grid(True)
#     ax[1].grid(True)
#     ax[2].grid(True)
#
#     ax[0].legend(loc="upper right")
#     ax[1].legend(loc="upper right")
#     ax[2].legend(loc="upper right")
#
#     plt.tight_layout()
#
#     d0 = fo_rev[-aew_block_size:]
#     row_0_x_max = len(d0)
#     row_0_x = np.arange(row_0_x_max)
#
#     a = aew_audio_refs[0]
#     b8_start = ( aew_block_size * 2)
#     b8_end = b8_start + aew_block_size
#
#     d1 = a[b8_start:b8_end]
#     row_1_x_max = len(d1)
#     row_1_x = np.arange(row_1_x_max)
#
#     d2 = np.abs(d0 - d1)
#     row_2_x_max = len(d2)
#     row_2_x = np.arange(row_2_x_max)
#
#     line_0.set_data(row_0_x, d0)
#     line_1.set_data(row_1_x, d1)
#     line_2.set_data(row_2_x, d2)
#
#     # Set X-axis limits
#     ax[0].set_xlim(0, row_0_x_max - 1)
#     ax[1].set_xlim(0, row_1_x_max - 1)
#     ax[2].set_xlim(0, row_2_x_max - 1)
#
#     # Set Y-axis limits
#     ax[0].set_ylim(-1.0, +1.0)
#     ax[1].set_ylim(-1.0, +1.0)
#
#     ax[2].relim()
#     ax[2].autoscale_view(scalex=False, scaley=True)
#
#     plt.show(block=True)
#
# else:
#
#     pass


# write("test.wav", 48000, test_indata);exit()

# rng = np.random.default_rng()
#
# oob_random = rng.normal(
#     loc=-0.0,
#     scale=2.0,
#     size=(81600, 2)
# ).astype(np.float32)
#
# oob_max_abs_norm = np.max(np.abs(oob_random))
# gain = 0.5 / oob_max_abs_norm
# oob_random *= gain
#
# indata_random = rng.normal(
#     loc=-0.0,
#     scale=2.0,
#     size=(81600, 2)
# ).astype(np.float32)
#
# indata_max_abs_norm = np.max(np.abs(indata_random))
# gain = 0.2 / indata_max_abs_norm
# indata_random *= gain
#
# rec_ref_02_stereo = np.column_stack((rec_ref_02, rec_ref_02))
#
# test_indata = np.concatenate((oob_random, rec_ref_02_stereo+indata_random, oob_random), axis=0)
#
# test_frames = len(test_indata[:, 0])

# write("test.wav", 48000, test_indata);exit()

# Create the dialogue heard when the caller has reached the
# maximum number of free telephone competition entries
# free_entries_expired_dialogue: CallDialogue = {
#     "action_phrases": [action_phrase_01],
#     "live_buffer": np.array([]),
#     "block_count": 0
# }
# =====================================================================
# Get the recorded reference phrase to detect when the callers' maximum
# number of entries has been reached
# =====================================================================
# REC_REF_01_FNAME = "../Master/Recordings/YOU_HAVE_REACHED.wav"

# Read .WAV file into Numpy 1D array
# rec_ref_01_sample_rate, rec_ref_01_audio = read(REC_REF_01_FNAME)

# Make sure array has Numpy float32 data
# rec_ref_01 = np.asarray(rec_ref_01_audio, dtype=np.float32)

# Create audio buffer to compute cross-correlation of reference audio with target audio
# live_buffer_01_length = len(rec_ref_01) + BLOCK_SIZE
# live_buffer_01 = np.zeros((1, live_buffer_01_length), dtype=np.float32).ravel()


# if live_block_count == 6:
#
#     fig_, ax_ = plt.subplots()
#     line_0, = ax_.plot([], [], color="red", label="live block 7: before")
#     line_1, = ax_.plot([], [], color="purple", label="awe block 7: actual")
#     line_2, = ax_.plot([], [], color="green", label="abs diff")
#     ax_.grid(True)
#     ax_.legend(loc="upper right")
#
#     x_max = len(test_indata[::6, 0])
#     x = np.arange(x_max)
#
#     line_0.set_data(x, test_indata[::6, 0])
#     line_1.set_data(x, aew_audio_refs[0][0:416] - 1.0)
#
#     a = (test_indata[::6, 0] - aew_audio_refs[0][0:416])*10.0 - 3.0
#     line_2.set_data(x, a)
#
#     ax_.set_xlim(0, x_max)
#     ax_.set_ylim(-4.0, +4.0)
#
#     plt.grid(True)
#
#     plt.show(block=True)
#

# =====================================================================
# Load recorded reference phrase to detect when the caller's telephone
# entry has been confirmed
# =====================================================================
# REC_REF_03_FNAME = "../Master/Recordings/YOU_HAVE_BEEN_ENTERED_48KHz_left_channel_float32.wav"

# Read .WAV file into Numpy 1D array
# rec_ref_03_sample_rate, rec_ref_03_audio = read(REC_REF_03_FNAME)

# Make sure array has Numpy float32 data
# rec_ref_03 = np.asarray(rec_ref_03_audio, dtype=np.float32)
# print(f"rec_ref_03.shape: {rec_ref_03.shape}")

# Create the action phrase object for the phrase heard when the caller's
# maximum number of free entries have been reached
# action_phrase_01: ActionPhrase = {
#     "ref": rec_ref_01,
#     "event_action": "END_CALL",
#     "phrase_detected": False
# }
# Create the action phrase object for the phrase heard when the caller's
# free telephone entry has been confirmed
# action_phrase_03: ActionPhrase = {
#     "ref": rec_ref_03,
#     "event_action": "END_CALL",
#     "phrase_detected": False
# }

# if min_max_abs_values is None:
#
#     min_max_abs_values = np.max(abs_values)
#
# elif min_max_abs_values < np.max(abs_values):
#
#     min_max_abs_values = np.max(abs_values)
#
#     ref_abs_values = ref_phrase.copy()
#
#     tgt_abs_values = target.copy()
#
# else:
#
#     pass


# def update_subplots(line0, line1, line2,
#                 new_data0, new_data1, new_data2):
#
#     x_max = 3000
#     x_complete = np.arange(x_max)
#
#     lines = (line0, line1, line2)
#     data = (new_data0, new_data1, new_data2)
#
#     for line, new_data in zip(lines, data):
#
#         x_prepend = x_max - len(new_data)
#
#         y_prepend = np.zeros(x_prepend, dtype=np.float32)
#
#         y_complete = np.concatenate(
#             (y_prepend, new_data),
#             dtype=np.float32
#         )
#
#         line.set_data(x_complete, y_complete)
#
#         line.axes.set_xlim(0, x_max)
#
#     plt.draw()
#
#     # plt.pause(0.1)
#
#     plt.ioff()
#
#     plt.show()
#
#     return

# def setup_plot():
#
#     # Initialise plot once
#     plt.ion()
#
#     line, = plt.plot([], [])
#
#     plt.ylim(-0.6, +0.6)
#
#     plt.grid(True)
#
#     return line
#
# def update_plot(new_data):
#
#     x_max = 3000
#     x_prepend = x_max - len(new_data)
#     y_prepend = np.zeros(x_prepend, dtype=np.float32)
#
#     x_complete = np.arange(x_max)
#
#     y_complete = np.concatenate((y_prepend, new_data), dtype=np.float32)
#
#     plot_line.set_data(x_complete, y_complete)
#
#     plt.xlim(0, x_max)
#
#     plt.draw()
#
#     plt.pause(0.1)
#
#     return

#


    # detect buffer
    # line_0_red,  = ax[0].plot([], [], color="red", marker=".", linestyle="None")
    # line_0_blue, = ax[0].plot([], [], color="blue", marker=".", linestyle="None")
    # line_0_red,  = ax[0].plot([], [], color="red")
    # line_0_blue, = ax[0].plot([], [], color="blue")

    # line_0_disp_g, = ax[0].plot([], [], color="green")
    # line_0_disp_b, = ax[0].plot([], [], color="blue")

    # Reference phrase
    # line_1_red, = ax[1].plot([], [], color="red", marker=".", linestyle="None")
    # line_1_blue, = ax[1].plot([], [], color="blue", marker=".", linestyle="None")
    # line_1_red, = ax[1].plot([], [], color="red")
    # line_1_blue, = ax[1].plot([], [], color="blue")

# def clear_console():
#
#     for i in range(10):
#
#         print()
#
#     print("\033[2J\033[H", end="")
#
#     return
#
# def update_2_subplots(l0, l1, d0, d1):
#
#     x = np.arange(len(d0))
#
#     l0.set_data(x, d0)
#
#     l1.set_data(x, d1)
#
#     l0.axes.set_xlim(0, len(d0))
#     l1.axes.set_xlim(0, len(d1))
#
#     plt.draw()
#
#     plt.ioff()
#
#     plt.show()
#
#     return
# def setup_fb_rp_subplots():
#     # Initialise plot once
#     plt.ion()
#
#     fig, ax = plt.subplots()
#
#     line_0, = ax[0].plot([], [])
#     line_1, = ax[0].plot([], [])
#
#     for a in ax:
#         a.set_ylim(-0.6, +0.6)
#         a.grid(True)
#
#     plt.tight_layout()
#
#     return line0, line1, line2
# def update_fb_rf_subplots(db_line_r, db_line_b, rf_line_disp_g, rf_line_disp_b,
#                           rp_line_r, rp_line_b, db_data, rf_data):
#     x_max = len(db_data)
#
#     x_common = np.arange(x_max)
#
#     rf_data_tz = np.zeros(x_max - len(rf_data), dtype=np.float32)
#
#     rf_data = np.concatenate((rf_data, rf_data_tz), dtype=np.float32)
#
#     # Detect Buffer
#     db_line_r.set_data(x_common[:484], db_data[:484])
#     db_line_b.set_data(x_common[484:], db_data[484:])
#
#     db_line_r.axes.set_xlim(0, x_max)
#     db_line_b.axes.set_xlim(0, x_max)
#
#     db_line_r.set_label("detect buffer")
#     db_line_r.axes.legend(loc="upper right")
#
#     # Displaced Reference Phrase
#     rf_line_disp_g.set_data(x_common[:484], rf_data[:484] - db_data[:484])
#     rf_line_disp_b.set_data(x_common[484:], rf_data[484:] - db_data[484:])
#
#     rf_line_disp_g.axes.set_xlim(0, x_max)
#     rf_line_disp_b.axes.set_xlim(0, x_max)
#
#     rf_line_disp_g.set_label("detect buffer")
#     rf_line_disp_b.axes.legend(loc="upper right")
#
#     # Reference Phrase
#     rp_line_r.set_data(x_common[:484], rf_data[:484])
#     rp_line_b.set_data(x_common[484:], rf_data[484:])
#
#     rp_line_r.axes.set_xlim(0, x_max)
#     rp_line_b.axes.set_xlim(0, x_max)
#
#     rp_line_r.set_label("reference phrase")
#     rp_line_r.axes.legend(loc="upper right")
#
#     plt.draw()
#
#     plt.ioff()
#
#     plt.show()
#
#     return

# def setup_abs_diffs_plot():
#
#     plt.ion()
#
#     fig, ax = plt.subplots()
#
#     line_0, = ax.plot([], [], color="green")
#
#     return line_0
#
# def update_abs_diffs_plot(l0, d0, d1):
#
#     x = np.arange(len(d0))
#
#     diffs = np.abs(d0-d1)
#
#     l0.set_data(x, diffs)
#
#     l0.axes.set_xlim(0, len(diffs))
#
#     l0.axes.set_ylim(-1.2, 1.2)
#
#     l0.axes.grid(True)
#
#     plt.draw()
#
#     plt.ioff()
#
#     plt.show()
#
#     return

    # def key_pressed(event):
    #
    #     if event.key == " ":
    #
    #         print("Got here  ")
    #
    #         update_db_rp_plot_lines(line_0, line_1, data_0, data_1)
    #
    #         ax.relim()
    #
    #         ax.autoscale_view()
    #
    #         fig.canvas.draw_idle()
    #
    # fig.canvas.mpl_connect("key_press_event", key_pressed)
    #
    # plt.show()
    #
    # return line_0, line_1
# def setup_db_rp_plot_lines():
#
#     plt.ion()
#
#     fig, ax = plt.subplots()
#
#     line_0, = ax.plot([], [], color="blue")
#     line_1, = ax.plot([], [], color="red")
#
#     ax.set_ylim(-1.2, +1.2)
#     ax.grid(True)
#
#     plt.tight_layout()
#     plt.show()
#
#     return fig, ax, line_0, line_1
#
# def update_db_rp_plot_lines(fig, ax, l0, l1, d0, d1):
#
#     x0 = np.arange(len(d0))
#     x1 = np.arange(len(d1))
#
#     l0.set_data(x0, d0)
#     l1.set_data(x1, d1)
#
#     ax.relim()
#     ax.autoscale_view(scalex=True, scaley=False)
#
#     fig.canvas.draw_idle()
#     fig.canvas.flush_events()
#
#     return

# b = dialogues[dialogue_index]["live_block_count"]
# if b > 5:
#
#     d2 = live_blocks_rm[::DOWN]
#     d2 = d2[:aew_block_size]
#     d2 = d2[::-1]
#
#     aew_audio = dialogue["action_event_words"][aew_index]["aew_audio_ref"]
#
#     d3 = aew_audio[0:aew_block_size] - 0.5
#
#     abs_values = np.abs(d2-d3)
#
#     d0 = abs_values
#
#     d1 = np.zeros(len(abs_values)) - 0.5
#
#     update_db_rp_plot_lines(fig, ax, l0, l1, l2, l3, d0, d1, d2, d3)
#
#     while key_has_not_been_pressed:
#
#         plt.pause(0.1)
#
#     key_has_not_been_pressed = True
#
# else:
#
#     pass
#
# block_count = dialogues[0]["live_block_count"]
# # print(f"block_count: {block_count}")
#
# if block_count > 10 and len(aew_detection_buffer) < (aew_audio_length + 400):
#
#     a = np.zeros(len(abs_values)) - 0.6
#     b = aew_audio - 0.8
#     update_db_rp_plot_lines(fig, ax, l0, l1, l2, l3, abs_values, a, aew_detection_buffer, b)
#
#     while key_has_not_been_pressed:
#         plt.pause(0.1)
#
#     key_has_not_been_pressed = True
#
# else:
#
#     pass
#
# def setup_plot_lines():
#
#     plt.ion()
#
#     fig, ax = plt.subplots(2, 1)
#
#     top_line_0, = ax[0].plot([], [], color="red",    label="top_data_0")
#     top_line_1, = ax[0].plot([], [], color="purple", label="top_data_1")
#     top_line_2, = ax[0].plot([], [], color="green",  label="top_data_2")
#     top_line_3, = ax[0].plot([], [], color="orange", label="top_data_3")
#     top_line_4, = ax[0].plot([], [], color="blue",   label="top_data_4")
#     top_line_5, = ax[0].plot([], [], color="pink",   label="top_data_5")
#
#     top_lines = [top_line_0, top_line_1, top_line_2, top_line_3, top_line_4, top_line_5]
#
#     bottom_line_0, = ax[1].plot([], [], color="blue",  label="bottom_data_0")
#     bottom_line_1, = ax[1].plot([], [], color="green", label="bottom_data_1")
#
#     bottom_lines = [bottom_line_0, bottom_line_1]
#
#     ax[0].grid(True)
#     ax[1].grid(True)
#
#     ax[0].legend(loc="upper right")
#     ax[1].legend(loc="upper right")
#
#     fig.canvas.mpl_connect("key_press_event", on_press)
#
#     plt.tight_layout()
#     plt.show(block=False)
#
#     plt.pause(0.1)
#
#     return fig, ax, top_lines, bottom_lines
#
# def update_plot_lines(fig, ax, top_lines, bottom_lines, top_data, bottom_data):
#
#     top_x_max = len(top_data[0])
#     top_x = np.arange(top_x_max)
#
#     bottom_x_max = len(bottom_data[0])
#     bottom_x = np.arange(bottom_x_max)
#
#     for line_index, line_value in enumerate(top_lines):
#
#         line_value.set_data(top_x, top_data[line_index] - line_index)
#
#     for line_index, line_value in enumerate(bottom_lines):
#
#         line_value.set_data(bottom_x, bottom_data[line_index])
#
#     ax[0].set_xlim(0, top_x_max)
#     ax[0].set_ylim(-5.5, +0.5)
#
#     # ax[1].set_xlim(0, bottom_x_max)
#     ax[1].set_xlim(0, bottom_x_max)
#     ax[1].set_ylim(-1.0, +1.0)
#
#     fig.canvas.draw_idle()
#
#     plt.grid(True)
#
#     plt.pause(0.01)
#
#     ax[0].relim()
#     ax[0].autoscale_view(scalex=True, scaley=False)
#
#     ax[1].relim()
#     ax[1].autoscale_view(scalex=True, scaley=False)
#
#     return
# if not True:
    #
    #     td = [np.zeros(100), np.zeros(100), np.zeros(100),
    #           np.zeros(100), np.zeros(100), np.zeros(100)]
    #
    #     leading_zeros_length = ( BLOCKS_PER_AEW + 1 ) * live_block_size
    #
    #     bd_0 = np.concatenate((np.zeros(leading_zeros_length-len(live_history_buffer)), live_history_buffer))
    #
    #     bd_1 = np.concatenate((np.zeros(leading_zeros_length-len(filter_input)), filter_input))
    #
    #     print(len(bd_0), len(bd_1))
    #
    #     bd = [bd_0, bd_1 - 0.5]
    #
    #     update_plot_lines(fig, ax, tls, bls, td, bd)
    #
    #     while key_has_not_been_pressed:
    #
    #         plt.pause(0.01)
    #
    #     key_has_not_been_pressed = True
