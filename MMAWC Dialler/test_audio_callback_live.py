import numpy.typing as npt
from typing import TypedDict
from tools import *
from scipy.io.wavfile import read, write
from scipy.signal import resample_poly
import sys
sys.path.append("/Users/StephenLearmonth/Personal/MMAWC - Dialler/Master")

BLACKHOLE_DEVICE = find_blackhole_device()
LIVE_SAMPLE_RATE = 24000
DETECT_SAMPLE_RATE = int(LIVE_SAMPLE_RATE / 3)
BLOCK_PERIOD = np.float32(0.1)
BLOCK_SIZE = np.int16(LIVE_SAMPLE_RATE * BLOCK_PERIOD )

# Define the class to capture the configuration for a
# competition call phrase to be detected
class ActionPhrase(TypedDict):
    event_action: str
    phrase_detected: bool
    ref: npt.NDArray[np.float32]

# Define the class to hold all the actionable detectable
# phrases in the competition
class CallDialogue(TypedDict):
    action_phrases: list[ActionPhrase]
    live_buffer: npt.NDArray[np.float32]
    block_count: int

# =====================================================================
# Recorded reference phrase to detect when the caller is invited to
# press 1 on their key pad
# =====================================================================
REC_REF_02_FNAME = "Master/Recordings/PRESS_1_ON_YOUR_KEY_PAD__44.28s_45.6s_8k_float32_10400.wav"

# Read .WAV file into Numpy 1D array
rec_ref_02_sample_rate, rec_ref_02_audio = read(REC_REF_02_FNAME)

# Make sure array has Numpy float32 data
rec_ref_02 = np.asarray(rec_ref_02_audio, dtype=np.float32)

# =====================================================================
# Recorded reference phrase to detect when the caller's telephone entry
# has been confirmed
# =====================================================================
REC_REF_03_FNAME = "Master/Recordings/YOU_HAVE_BEEN_ENTERED__54.55s_55.32s_8k_float32_5600.wav"

# Read .WAV file into Numpy 1D array
rec_ref_03_sample_rate, rec_ref_03_audio = read(REC_REF_03_FNAME)

# Make sure array has Numpy float32 data
rec_ref_03 = np.asarray(rec_ref_03_audio, dtype=np.float32)

# Create the action phrase object for the phrase heard when the caller
# is asked to press 1 to enter the competition
action_phrase_02: ActionPhrase = {
    "ref": rec_ref_02,
    "event_action": "NEXT_ACTION_PHRASE",
    "phrase_detected": False
}

# Create the action phrase object for the phrase heard when the caller's
# free telephone entry has been confirmed
action_phrase_03: ActionPhrase = {
    "ref": rec_ref_03,
    "event_action": "END_CALL",
    "phrase_detected": False
}

# Create the call dialogue object heard when the caller still
# has free telephone competition entries
free_entries_remaining_dialogue: CallDialogue = {
    "action_phrases": [action_phrase_02, action_phrase_03],
    "live_buffer": np.array([]),
    "block_count": 0
}

dialogues: list[CallDialogue] = [free_entries_remaining_dialogue]

phrase_not_detected = True

det_count = 0

def prepare_live_audio(audio_24k_float32, up_sample, down_sample):
    """
    The purpose of this function is to amplify the stereo audio data
    from the live competition line stored in a Numpy 2D array of shape
    (BLOCK_SIZE, 2), where BLOCK_SIZE is 0.1 seconds of live audio
    sampled at 24kHz, followed by down-sampling by a factor of
    'down_sample_rate'

    The amplified and down-sampled audio data is returned as a Numpy 2D array

    :param audio_24k_float32:
    :param up_sample:
    :param down_sample:
    :return: audio_8k
    """

    audio_24k_float32_left = np.asarray(audio_24k_float32[:, 0], dtype=np.float32).ravel()

    audio_24k_float32_right = np.asarray(audio_24k_float32[:, 1], dtype=np.float32).ravel()

    abs_max_left = np.max(np.abs(audio_24k_float32_left))

    abs_max_right = np.max(np.abs(audio_24k_float32_right))

    TARGET_LEVEL = 0.95

    if 0 < abs_max_left < 0.25:

        gain = TARGET_LEVEL / abs_max_left

        audio_24k_float32_left *= gain

    else:

        pass

    if 0 < abs_max_right < 0.25:

        gain = TARGET_LEVEL / abs_max_right

        audio_24k_float32_right *= gain

    else:

        pass

    audio_down_sample_left = resample_poly(audio_24k_float32_left, up=up_sample, down=down_sample)

    audio_down_sample_right = resample_poly(audio_24k_float32_right, up=up_sample, down=down_sample)

    audio_down_sample_left = np.asarray(audio_down_sample_left, dtype=np.float32)

    audio_down_sample_right = np.asarray(audio_down_sample_right, dtype=np.float32)

    audio_8k_float32 = np.column_stack((audio_down_sample_left, audio_down_sample_right))

    return audio_8k_float32

def audio_callback(indata, frames, time_info, status):

    # 0372 380 9204

    global phrase_not_detected, dialogues, det_count

    global callback_count, whileloop_count, live_data

    indata_8k = prepare_live_audio(indata, 1, 3)

    if len(live_data) < (800 * 200):

        # indata *= 5

        print(f"\rlen(live_data): {len(live_data)}", end="")
        # print(f"\rlen(live_data): {len(live_data)}", end="")

        live_data = np.concatenate((live_data, indata_8k[:, 0].ravel()))
        # live_data = np.concatenate((live_data, indata[:, 0].ravel()))

        return

    else:

        phrase_not_detected = False

        return





    callback_count += 1

    dialogue_idx = 0; phrase_idx = 0

    sufficient_live_buffer = False

    # Get the next dialogue
    dialogue = dialogues[dialogue_idx]

    # Get the live call buffer for this current dialogue
    live_buffer = dialogue["live_buffer"]

    # Get the current reference audio phrase
    ref_phrase = dialogue["action_phrases"][phrase_idx]["ref"]

    # Get the length of the next reference audio phrase to be detected
    phrase_length = len(ref_phrase)

    # Yes, so add the current single channel audio block to the live buffer
    live_buffer = np.concatenate((live_buffer, indata_8k[:, 0].ravel()))

    # compute the length of the live buffer
    live_buffer_length = len(live_buffer)

    # Update original buffer
    dialogues[dialogue_idx]["live_buffer"] = live_buffer

    # Update the block count
    dialogues[dialogue_idx]["block_count"] += 1

    # Are there enough live call audio in the live buffer?
    if live_buffer_length > phrase_length - 1:

        # Yes, indicate it
        sufficient_live_buffer = True

    else:

        pass

    while sufficient_live_buffer and phrase_not_detected:

        whileloop_count += 1

        # print(f"\r Callback_count: {callback_count}; whileloop_count: {whileloop_count}", end="")

        # No, so get the next target of live call audio samples
        target = live_buffer[0: phrase_length]

        # See if the reference audio sample is detected in the target
        detected = detect(ref_phrase, target)

        # Is the reference detected
        if detected:

            # Yes, so indicate it
            phrase_not_detected = False

        else:

            # No, so delete the first audio sample frame from the live buffer
            live_buffer = live_buffer[1:]

            # Update original live buffer array
            dialogues[dialogue_idx]["live_buffer"] = live_buffer

            # print(f"\rlen(live_buffer): {len(live_buffer)}; phrase_length: {phrase_length}", end="")

            if len(live_buffer) < phrase_length:

                sufficient_live_buffer = False

            else:

                pass

    # print(f"Callback_count: {callback_count}; whileloop_count: {whileloop_count}")
    print()

    return

callback_count = 0
whileloop_count = 0
live_data = np.array([])

with sd.InputStream(
        device=BLACKHOLE_DEVICE,
        samplerate=LIVE_SAMPLE_RATE,
        channels=2,
        dtype="float32",
        callback=audio_callback,
        blocksize=BLOCK_SIZE):

    try:

        while phrase_not_detected:

            pass

        write("test.wav", 8000, live_data)

    finally:
        print()
        print("End of live call.")
        print()




