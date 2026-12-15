import sys
from wsgiref.simple_server import server_version

from scipy.io.wavfile import read, write
sys.path.append("/")
import numpy as np
from scipy.signal import firwin, lfilter
from scipy.signal import fftconvolve
from pathlib import Path
from enum import Enum
import json

#####################################################################
#
#  This program reads the full stereo 48Khz sampled NumPy float32
#  .WAV file recording of the live Make Me A Winner competition line
#  for free telephone entries, extracts out three portions of the
#  live call speech audio which the dialler program will use to
#  attempt to identify the dialogue type and the call event type.
#
# Valid dialogue types are;
#
#   FREE_ENTRIES_REMAINING
#   MAX_ENTRIES_REACHED
#
# Valid call event types are;
#
#   START_OF_DIALOGUE
#   CONFIRMATION_OF_NUMBER
#   CONFIRMATION_OF_ENTRY
#
#  The three speech extracts are sinc-interpolated between consecutive
#  samples of the 48KHz live call audio to generate 10 versions of the
#  sampled extract at regularly-spaced inter-sample points in the original
#  48KHz sampled live call audio.
#
#  The extracts are then band-limited filtered using a low-pass linear-phase
#  response FIR filter with a cut-off frequency of 3.4Khz before being
#  down-sampled to 8KHz and saved as .WAV files in three separate directories.
#
#####################################################################

class DialogueType(Enum):

    NOT_IDENTIFIED = 0
    FREE_ENTRIES_REMAINING = 1
    MAX_ENTRIES_REACHED = 2

class CallEventType(Enum):

    START_OF_DIALOGUE = 0
    CONFIRMATION_OF_NUMBER = 1
    CONFIRMATION_OF_ENTRY = 2

PRINT_DEBUG_ON = True
PRINT_DEBUG_ON = not PRINT_DEBUG_ON

def compute_fract_sinc_ip(audio_in_, frct_shft_):
    """
    Compute the fractional sinc interpolation of
    the input Numpy 1d array of audio samples.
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

def extract_speech(dialogue_type_: DialogueType, call_event_type_: CallEventType, speech_extracts_info_: list):

    # Define the sampling rate used when recording the live call audio
    LIVE_CALL_SAMPLE_RATE = 48_000

    # Define the effective sampling rate of the Extracted Live Call Speech
    # Reference for call event detection used after band-limited filtering
    # of the extracted live call speech and down-sampling to 8KHz
    ESR_SAMPLE_RATE = 8_000

    # Define the full pathname to the .WAV file where the recorded
    # live call audio is located
    LIVE_CALL_AUDIO_DIR = Path(f"../full_dialogues") / Path(dialogue_type_.name)

    # Define the down-sampling rate
    DOWN_SAMPLING_RATE = int(LIVE_CALL_SAMPLE_RATE / ESR_SAMPLE_RATE)

    # The number of stereo live call audio samples passed in each callback
    LIVE_CALL_BLOCK_SIZE = 2_400

    LIVE_CALL_BLOCKS_PER_SEC = int(LIVE_CALL_SAMPLE_RATE / LIVE_CALL_BLOCK_SIZE)

    # Define the constants for the low-pass linear-phase response
    # FIR filter
    NUM_OF_FILTER_TAPS = 127
    CUTOFF_FREQ = 3_600

    # Read the live call sample rate and the live call stereo audio data
    # from the .WAV file
    LIVE_CALL_AUDIO_FILENAME: str = ""

    if dialogue_type_ in ( DialogueType.FREE_ENTRIES_REMAINING,
                           DialogueType.MAX_ENTRIES_REACHED):

        LIVE_CALL_AUDIO_FILENAME = f"{dialogue_type_.name}_TRIM.wav"

    else:

        pass

    LIVE_CALL_AUDIO_FULL_PATH_TO_FILE = LIVE_CALL_AUDIO_DIR / LIVE_CALL_AUDIO_FILENAME

    live_sample_rate, live_call_audio = read(LIVE_CALL_AUDIO_FULL_PATH_TO_FILE)

    # Generate FIR linear-phase low-pass filter co-efficients
    FIR_COEFFS = firwin(
        NUM_OF_FILTER_TAPS,
        CUTOFF_FREQ,
        fs=LIVE_CALL_SAMPLE_RATE
    ).astype(np.float32)

    # Create denominator co-efficients for FIR filter implementation
    DENOM_COEFFS = np.array([1.0], dtype=np.float32)

    NUM_FRACT_OFFSETS = 10

    # Loop through list of speech extract data to create the speech extracts
    # and save them to .WAV files
    number_of_extracts = len(speech_extracts_info_) - 1

    for extract_index, extract in enumerate(speech_extracts_info_[:number_of_extracts]):

        # Define the start time in seconds from the start of the live call
        # audio to where the aew "...thanks.." starts to be heard.
        LIVE_CALL_ESR_TIME_START = extract["start"]

        # Define the number of samples in the NumPy array of live call audio
        # samples from the start of the array to where the aew "...you have..."
        # starts to be heard.
        LIVE_CALL_ESR_SAMPLE_START = int(LIVE_CALL_ESR_TIME_START * LIVE_CALL_SAMPLE_RATE)

        if PRINT_DEBUG_ON:

            print()
            print(f"LIVE_CALL_ESR_SAMPLE_START: {LIVE_CALL_ESR_SAMPLE_START:_}")

        else:

            pass

        # Define the time in seconds in the live call audio representing
        # the duration of the aew "...thanks...".
        LIVE_CALL_ESR_TIME_DURATION = extract["duration"]

        LIVE_CALL_ESR_SAMPLE_DURATION = int(LIVE_CALL_ESR_TIME_DURATION * LIVE_CALL_SAMPLE_RATE)

        # Define the start of sinc filtering before the start of the aese
        LIVE_CALL_PRELUDE_SAMPLE_START = LIVE_CALL_ESR_SAMPLE_START - LIVE_CALL_ESR_SAMPLE_START

        if PRINT_DEBUG_ON:

            print(f"LIVE_CALL_PRELUDE_SAMPLE_START: {LIVE_CALL_PRELUDE_SAMPLE_START:_}")

        else:

            pass

        # Define the end of sinc filtering before the start of the aew
        LIVE_CALL_ESR_SAMPLE_END = (LIVE_CALL_ESR_SAMPLE_START +
                                      LIVE_CALL_ESR_SAMPLE_DURATION +
                                      LIVE_CALL_ESR_SAMPLE_START)
        if PRINT_DEBUG_ON:

            print(f"LIVE_CALL_ESR_SAMPLE_END: {LIVE_CALL_ESR_SAMPLE_END:_}")

        else:

            pass

        # loop through list of sample offsets for each of the .WAV files
        esr_audio_ref_len = 0
        esr_audio_ref_blocks = 0

        esr_detection_sample_start = int(LIVE_CALL_ESR_SAMPLE_START / DOWN_SAMPLING_RATE)

        if PRINT_DEBUG_ON:

            print(f"esr_detection_sample_start: {esr_detection_sample_start:_}")

        else:

            pass

        esr_detection_sample_duration = int(LIVE_CALL_ESR_SAMPLE_DURATION / DOWN_SAMPLING_RATE)

        if PRINT_DEBUG_ON:

            print(f"esr_detection_sample_duration: {esr_detection_sample_duration:_}")

        else:

            pass

        # Compute sinc filtering output
        sinc_input = live_call_audio[LIVE_CALL_PRELUDE_SAMPLE_START:LIVE_CALL_ESR_SAMPLE_END, 0]

        # Generate list of 10 fractional offsets, 0.0, 0.1, ..., 0.8, 0.9
        fract_offsets = [i / 10 for i in range(NUM_FRACT_OFFSETS)]

        call_event_dir = Path(dialogue_type.name.lower()) / call_event_type_.name.lower()

        # next_speech_extract_dir = call_event_dir / Path(f"SPEECH_EXTRACT_{extract_index}")
        next_speech_extract_dir = call_event_dir / Path(f"DETECTION_ATTEMPT_{extract_index}")

        next_speech_extract_dir.mkdir(parents=True, exist_ok=True)

        for offset in fract_offsets:

            # Perform fractional sinc interpolation
            sinc_output = compute_fract_sinc_ip(sinc_input, offset)

            # Create initial state of filter taps
            filter_state = np.zeros(NUM_OF_FILTER_TAPS - 1, dtype=np.float32)

            # Set input to filter for FIR low-pass filtering
            filter_input = sinc_output

            # Perform antialiasing and down-sampling of live call audio
            # noinspection PyTypeChecker
            filter_output, filter_state = lfilter(
                FIR_COEFFS,
                DENOM_COEFFS,
                filter_input,
                axis=0,
                zi=filter_state
            )

            # aew audio reference with no transient startup samples
            aew_audio_ref_transients_removed = filter_output[(NUM_OF_FILTER_TAPS - 1):]

            # Live call audio down-sampled to 8KHz
            live_call_audio_down_sampled = aew_audio_ref_transients_removed[::DOWN_SAMPLING_RATE]

            # Select only the first filtered 8k audio samples containing the aew
            esr_audio_selection = live_call_audio_down_sampled[esr_detection_sample_start:
                                                                esr_detection_sample_start +
                                                                esr_detection_sample_duration].copy()

            if offset == 0:

                esr_audio_ref_len = len(esr_audio_selection)
                esr_audio_ref_blocks = esr_audio_ref_len / (LIVE_CALL_BLOCK_SIZE / DOWN_SAMPLING_RATE)

            else:

                pass

            # Create full filename and filepath to the aew .WAV file
            ESR_FILENAME = f"SPEECH_EXTRACT_{int(offset * 10)}.wav"
            ESR_FULL_PATH_TO_FILE = next_speech_extract_dir / ESR_FILENAME

            # Write the action event word "...thanks..." audio samples to a .WAV audio file
            write(ESR_FULL_PATH_TO_FILE, ESR_SAMPLE_RATE, esr_audio_selection)

            DET_ATTEMPT_0_START = speech_extracts_info_[0]['start']
            DET_ATTEMPT_1_START = speech_extracts_info_[1]['start']
            DET_ATTEMPT_2_START = speech_extracts_info_[2]['start']
            END_OF_DET_ATTEMPTS = speech_extracts_info_[3]
            ESR_DURATION = speech_extracts_info_[0]["duration"]

            json_data = {
                "DETECTION_ATTEMPT_0" : int( ( DET_ATTEMPT_0_START + ESR_DURATION +
                                               DET_ATTEMPT_1_START) / 2 * LIVE_CALL_BLOCKS_PER_SEC ),
                "DETECTION_ATTEMPT_1" : int( ( DET_ATTEMPT_1_START + ESR_DURATION +
                                               DET_ATTEMPT_2_START) / 2 * LIVE_CALL_BLOCKS_PER_SEC ),
                "DETECTION_ATTEMPT_2" : int( ( DET_ATTEMPT_2_START + ESR_DURATION + END_OF_DET_ATTEMPTS) / 2 * LIVE_CALL_BLOCKS_PER_SEC )
            }

            abbreviation = "".join(
                word[0] for word in call_event_type.name.split("_")
            ).lower()

            # Create a local variable to hold the filename of the JSON file
            esr_block_limits_fname = f"{abbreviation}_esr_det_block_limits.json"

            # Save the sod esr detection block limits to the JSON file
            with open(esr_block_limits_fname, "w") as file:

                json.dump(json_data, file, indent=4)

        else:

            pass

        if PRINT_DEBUG_ON:

            print(f"esr_audio_ref_len:    {esr_audio_ref_len:_}")
            print(f"esr_audio_ref_blocks: {esr_audio_ref_blocks}")

        else:

            pass

    return

ALL_ARE_ON = True
# ALL_ARE_ON = not ALL_ARE_ON

#######################################################################
# Free Entries Remaining - Start of Dialogue
#######################################################################
# noinspection DuplicatedCode
FER_SOD_IS_ON = True
# FER_SOD_IS_ON = not FER_SOD_IS_ON

if FER_SOD_IS_ON or ALL_ARE_ON:

    # Create a dictionary to hold the start times and duration times of the three speech extracts
    EXTRACT_0 = {"start" : 1.439847, "duration" : 0.250}
    EXTRACT_1 = {"start" : 3.686723, "duration" : 0.250}
    EXTRACT_2 = {"start" : 6.384152, "duration" : 0.250}
    END_OF_DETECTION = (EXTRACT_2["start"] * 2.0 - EXTRACT_1["start"] + EXTRACT_2["duration"])

    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DETECTION]

    dialogue_type = DialogueType.FREE_ENTRIES_REMAINING

    call_event_type = CallEventType.START_OF_DIALOGUE

    extract_speech(dialogue_type, call_event_type, speech_extracts_info)

else:

    pass

#######################################################################
# Max Entries Reached - Start of Dialogue
#######################################################################

MER_SOD_IS_ON = True
# MER_SOD_IS_ON = not MER_SOD_IS_ON

if MER_SOD_IS_ON or ALL_ARE_ON:

    # Create a dictionary to hold the start times and duration times of the three speech extracts
    EXTRACT_0 = {"start" : 1.439847, "duration" : 0.250}
    EXTRACT_1 = {"start" : 3.686723, "duration" : 0.250}
    EXTRACT_2 = {"start" : 6.384152, "duration" : 0.250}
    END_OF_DETECTION = (EXTRACT_2["start"] * 2.0 - EXTRACT_1["start"] + EXTRACT_2["duration"])

    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DETECTION]

    dialogue_type = DialogueType.MAX_ENTRIES_REACHED

    call_event_type = CallEventType.START_OF_DIALOGUE

    extract_speech(dialogue_type, call_event_type, speech_extracts_info)

else:

    pass

#######################################################################
# Free Entries Remaining - Confirmation of Number
#######################################################################

# noinspection DuplicatedCode
FER_CON_IS_ON = True
# FER_CON_IS_ON = not FER_CON_IS_ON

if FER_CON_IS_ON or ALL_ARE_ON:

    # Create a dictionary to hold the start times and duration times of the three speech extracts
    EXTRACT_0 = {"start" : 37.982, "duration" : 0.250 }
    EXTRACT_1 = {"start" : 38.646, "duration" : 0.250}
    EXTRACT_2 = {"start" : 39.336, "duration" : 0.250}
    END_OF_DETECTION = (EXTRACT_2["start"] * 2.0 - EXTRACT_1["start"] + EXTRACT_2["duration"])
    print(END_OF_DETECTION)

    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DETECTION]

    dialogue_type = DialogueType.FREE_ENTRIES_REMAINING

    call_event_type = CallEventType.CONFIRMATION_OF_NUMBER

    extract_speech(dialogue_type, call_event_type, speech_extracts_info)

else:

    pass

#######################################################################
# Free Entries Remaining - Confirmation of Entry
#######################################################################

# noinspection DuplicatedCode
FER_COE_IS_ON = True
# FER_COE_IS_ON = not FER_COE_IS_ON

if FER_COE_IS_ON or ALL_ARE_ON:

    # Create a dictionary to hold the start times and duration times of the three speech extracts
    EXTRACT_0 = {"start" : 53.266, "duration" : 0.250 }
    EXTRACT_1 = {"start" : 54.465, "duration" : 0.250}
    EXTRACT_2 = {"start" : 55.261, "duration" : 0.250}
    END_OF_DETECTION = (EXTRACT_2["start"] * 2.0 - EXTRACT_1["start"] + EXTRACT_2["duration"])
    print(END_OF_DETECTION)

    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DETECTION]

    dialogue_type = DialogueType.FREE_ENTRIES_REMAINING

    call_event_type = CallEventType.CONFIRMATION_OF_ENTRY

    extract_speech(dialogue_type, call_event_type, speech_extracts_info)

else:

    pass
