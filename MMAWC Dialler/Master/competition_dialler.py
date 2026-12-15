from dialler_library import *
from scipy.io.wavfile import read
from typing import TypedDict
import numpy as np
import numpy.typing as npt
from scipy.signal import firwin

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
    aew_is_detected: bool
    aee_is_not_detected: bool
    blocks_per_aew: int
    live_block_size: int
    fir_coeffs: npt.NDArray[np.float32]
    denom_coeffs: npt.NDArray[np.float32]
    num_taps: int
    down_sampling_rate: int
    aew_audio_length: int
    num_of_subsample_offsets: int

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

    from scipy.signal import lfilter

    dialogue_index = 0; aew_index = 0

    subsequent_block_loaded = False

    # Get the next dialogue
    dialogue: LiveCallDialogue = dialogues[dialogue_index]

    aew_is_detected = dialogue["aew_is_detected"]

    aew_is_not_detected = dialogue["aew_is_not_detected"]

    live_history_buffer_is_ready = dialogue["live_history_buffer_is_ready"]

    blocks_per_aew = dialogue["blocks_per_aew"]

    aew_block_size = dialogue["aew_block_size"]

    live_block_size = dialogue["live_block_size"]

    fir_coeffs = dialogue["fir_coeffs"]

    denom_coeffs = dialogue["denom_coeffs"]

    num_taps = dialogue["num_taps"]

    down_sampling_rate = dialogue["down_sampling_rate"]

    aew_audio_length = dialogue["aew_audio_length"]

    num_of_subsample_offsets = dialogue["num_of_subsample_offsets"]

    initial_blocks_loaded = dialogue["initial_blocks_loaded"]

    # Get the list of aew audio sample references
    aew_audio_refs = dialogue["action_event_words"][aew_index]["aew_audio_refs"]

    # Fetch filter buffer
    live_history_buffer = dialogue["live_history_buffer"]

    # Fetch aew detection buffer
    aew_detection_buffer = dialogues[dialogue_index]["aew_detection_buffer"]

    live_history_buffer_is_ready = False

    dialogues[dialogue_index]["live_history_buffer_is_ready"] = live_history_buffer_is_ready

    # Append next block of live call audio samples to live
    # history buffer
    live_history_buffer = np.concatenate((live_history_buffer, indata[:, 0]),
                                         dtype=np.float32)

    filter_input = np.array([], dtype=np.float32)

    # Does the live history buffer contain enough live call
    # blocks (7 blocks) to load to start filtering?
    if len(live_history_buffer) == (blocks_per_aew + 2) * live_block_size:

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

        dialogues[dialogue_index]["live_history_buffer_is_ready"] = live_history_buffer_is_ready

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
            zi=dialogue["filter_state"]
        )

        dialogues[dialogue_index]["filter_state"] = filter_state

        if dialogues[dialogue_index]["filter_start"]:

            filtered_output = filter_output[num_taps - 1:]

            dialogues[dialogue_index]["filter_start"] = False

        else:

            filtered_output = filter_output

        filtered_output_ds = filtered_output[::down_sampling_rate]

        dialogues[dialogue_index]["filter_state"] = filter_state

        subsequent_block_not_loaded = not subsequent_block_loaded

        # Is this filter output from the initial live call blocks
        if initial_blocks_loaded and subsequent_block_not_loaded:

            # Yes, so select only the latest filtered and down-sampled
            # blocks (6 blocks) for aew detection
            aew_detection_buffer = filtered_output_ds[-( ( blocks_per_aew + 1 ) * aew_block_size ): ]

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

            # abs_arrays = [np.empty(0, dtype=np.float32) for _ in range(NUM_OF_OFFSETS)]

            # Get the next detection candidate
            next_det_cand = aew_detection_buffer[:aew_audio_length].copy()

            # Loop until through all offset aew audio references
            offset_index = 0
            offset_refs_remaining = True

            while aew_is_not_detected and offset_refs_remaining:

                # Get the next aew audio reference
                next_aew_audio_ref = aew_audio_refs[offset_index].copy()

                # abs_arrays[offset_index] = np.abs(next_aew_audio_ref - next_det_cand)

                # Check for successful detection with or without scaling
                aew_is_detected = check_for_detection(next_aew_audio_ref, next_det_cand)

                aew_is_not_detected = not aew_is_detected

                dialogues[dialogue_index]["aew_is_detected"] = aew_is_detected

                dialogues[dialogue_index]["aew_is_not_detected"] = aew_is_not_detected

                # Has the aew been detected?
                if aew_is_not_detected:

                    # No, so try the next aew audio reference
                    offset_index += 1

                    # Have all aew audio references been checked?
                    if offset_index > num_of_subsample_offsets - 1:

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

            # lbc = dialogues[dialogue_index]["live_block_count"]
            #
            # low_10 = aew_audio_length - 1
            # high_10 = low_10 + 50
            #
            # low_11 = aew_audio_length - 1
            # high_11 = (BLOCKS_PER_AEW + 1) * aew_block_size - 50
            #
            # # if (lbc == 10 and low_10 < len(aew_detection_buffer) < high_10):
            #
            # if ((lbc == 15 and low_10 < len(aew_detection_buffer) < high_10) \
            #         or \
            #     (lbc == 16   and low_11 < len(aew_detection_buffer) < high_11)):
            #
            #     data_0 = abs_arrays[0]
            #
            #     data_1 = next_det_cand
            #
            #     data_2 = aew_audio_refs[0]
            #
            #     update_figure_3_axes_3_lines(fig, ax, l0, l1, l2, data_0, data_1, data_2)
            #
            #     ax[0].text(
            #         0.05, 0.95,
            #         f"Live Block Count = {lbc}",
            #         transform=ax[0].transAxes,
            #         fontsize=12,
            #         verticalalignment="top"
            #     )
            #
            #     key_has_not_been_pressed =
            #     while key_has_not_been_pressed:
            #
            #         plt.pause(0.01)
            #
            #     key_has_not_been_pressed = True

            ######################################################
            #       DEBUG END
            ######################################################

            if aew_is_not_detected:

                aew_detection_buffer = aew_detection_buffer[1:]

                if len(aew_detection_buffer) < aew_audio_length:

                    live_history_buffer_is_ready = False

                    dialogues[dialogue_index]["live_history_buffer_is_ready"] = live_history_buffer_is_ready

                else:

                    pass

            else:

                pass

    else:

        pass

    return

# ==========================================================
# PRINT WELCOME MESSAGE
# ==========================================================

print()
print("------------------------------------------------------------------")
print("  Welcome to the Make Me A Winner Competition Free Entry Dialler  ")
print("------------------------------------------------------------------")
print()

num_wav_files = sum(1 for f in folder.glob("*.wav") if f.is_file())

# Define an empty list to hold the aew audio arrays
aew_audio_refs = [np.array([], dtype=np.float32) for _ in range(NUM_OF_OFFSETS)]

# Loop through the offset values to generate the NUM_OF_OFFSETS
# aew audio references and save them to .WAV files
next_filename = ""
for offset in range(NUM_OF_OFFSETS):

    # Create the filename and fullpath to the next .WAV file of aew samples
    next_filename = f"Resources/PLEASE_press_one_on_your_key_pad/PLEASE_{offset}.wav"
    # next_filename = f"../Master/Recordings/THANKS_you_have_been_entered_into/THANKS_{offset}.wav"

    # Load the sampling rate and audio samples for the next each .WAV file
    next_sample_rate, next_aew_ref = read(next_filename)

    # Add the next aew audio reference samples to the list
    aew_audio_refs[offset] = next_aew_ref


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

dialogues: list[LiveCallDialogue] = [free_entries_remaining_dialogue]

# =====================================================================
# Get the recorded reference phrase to detect when the callers' maximum
# number of entries has been reached
# =====================================================================
REC_REF_01_FNAME = "Recordings/YOU_HAVE_REACHED.wav"

# Read .WAV file into Numpy 1D array
rec_ref_01_sample_rate, rec_ref_01_audio = read(REC_REF_01_FNAME)

# Make sure array has Numpy float32 data
rec_ref_01 = np.asarray(rec_ref_01_audio, dtype=np.float32)

# Create audio buffer to compute cross-correlation of reference audio with target audio
live_buffer_01_length = len(rec_ref_01) + BLOCK_SIZE
live_buffer_01 = np.zeros((1, live_buffer_01_length), dtype=np.float32).ravel()

# =====================================================================
# Recorded reference phrase to detect when the caller is invited to
# press 1 on their key pad
# =====================================================================
REC_REF_02_FNAME = "Recordings/PRESS_1_ON_YOUR_KEY_PAD__44.28s_45.6s_8k_float32_10400.wav"

# Read .WAV file into Numpy 1D array
rec_ref_02_sample_rate, rec_ref_02_audio = read(REC_REF_02_FNAME)

# Make sure array has Numpy float32 data
rec_ref_02 = np.asarray(rec_ref_02_audio, dtype=np.float32)

# Create audio buffer to compute cross-correlation of reference audio with target audio
live_buffer_02_length = len(rec_ref_02_audio) + BLOCK_SIZE
live_buffer_02 = np.zeros((1, live_buffer_02_length), dtype=np.float32).ravel()

# =====================================================================
# Recorded reference phrase to detect when the caller's telephone entry
# has been confirmed
# =====================================================================
REC_REF_03_FNAME = "Recordings/YOU_HAVE_BEEN_ENTERED__54.55s_55.32s_8k_float32_5600.wav"

# Read .WAV file into Numpy 1D array
rec_ref_03_sample_rate, rec_ref_03_audio = read(REC_REF_03_FNAME)

# Make sure array has Numpy float32 data
rec_ref_03 = np.asarray(rec_ref_03_audio, dtype=np.float32)

# Create audio buffer to compute cross-correlation of reference audio with target audio
live_buffer_03_length = len(rec_ref_03) + BLOCK_SIZE
live_buffer_03 = np.zeros((1, live_buffer_03_length), dtype=np.float32).ravel()

refs = [rec_ref_01, rec_ref_02, rec_ref_03]

lives = [ [], [], [] ]

buffers = {
            "ref" : refs,
            "live" : lives
}

action_phrase_01: ActionPhrase = {
    "ref": buffers["ref"][0],
    "live_buffer": buffers["live"][0],
    "event_action": "END_CALL",
    "phrase_detected": False
}

action_phrase_02: ActionPhrase = {
    "ref": buffers["ref"][1],
    "live_buffer": buffers["live"][1],
    "event_action": "END_CALL",
    "phrase_detected": False
}

action_phrase_03: ActionPhrase = {
    "ref": buffers["ref"][2],
    "live_buffer": buffers["live"][2],
    "event_action": "END_CALL",
    "phrase_detected": False
}

free_entries_expired_dialogue: CallDialogue = {
    "action_phrases": [action_phrase_01]
}

free_entries_remaining_dialogue: CallDialogue = {
    "action_phrases": [action_phrase_02, action_phrase_03]
}

# competition_dialogues: list[CallDialogue] = [free_entries_expired_dialogue,
#                                              free_entries_remaining_dialogue]

competition_dialogues: list[CallDialogue] = [free_entries_remaining_dialogue]

# Get the telephone number for this week's free entry
free_entry_number = get_competition_entry_number()

# Get the desired SIM Line
sim_line = get_sim_line()

# Activate and launch the Phone app
activate_phone_app()


dial_status = True

for call in range(4):

    # Dial the free entry number and save it in the file
    if dial_status:

        dial_status = dial_free_entry_number(free_entry_number, dial_status, sim_line, competition_dialogues)

    else:

        dial_status = dial_free_entry_number(free_entry_number, dial_status, sim_line, competition_dialogues)

    time.sleep(3)


