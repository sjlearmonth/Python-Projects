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
# Valid detectable call event types are;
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

    UNSPECIFIED = 0
    FER_OR_MER = 1
    FER_ONLY = 2

class CallEventType(Enum):

    UNSPECIFIED = 0
    START_OF_DIALOGUE = 1
    CONFIRMATION_OF_NUMBER = 2
    CONFIRMATION_OF_ENTRY = 3

PRINT_DEBUG_ON = True
# PRINT_DEBUG_ON = not PRINT_DEBUG_ON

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

def extract_speech(dialogue_type_: DialogueType, call_event_type_: CallEventType,
                   speech_extracts_info_: list):
    """
    This function creates 3 sets of 10 extracted speech references for each of the three
    detectable call events;

    1. Start of Dialogue
    2. Conformation of Number
    3. Confirmation of Entry

    It saves extracted speech references as band-limited and down-sampled mono .WAV files.

    :param dialogue_type_:
    :param call_event_type_:
    :param speech_extracts_info_:
    :return: None
    """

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

    NUM_OF_SINC_INT_FILTER_TAPS = 33

    # Define the constants for the low-pass linear-phase response
    # FIR filter
    NUM_OF_FILTER_TAPS = 127; CUTOFF_FREQ = 3_600

    # Read the live call sample rate and the live call stereo audio data
    # from the .WAV file
    LIVE_CALL_AUDIO_FILENAME = f"{dialogue_type_.name}_TRIM.wav"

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

    NUMBER_OF_EXTRACTS = len(speech_extracts_info_) - 1

    # Loop through list of speech extract data to create the speech extracts
    # and save them to .WAV files
    for extract_index, extract in enumerate(speech_extracts_info_[:NUMBER_OF_EXTRACTS]):

        # Get the sample index into the live call audio marking the
        # start of the extracted speech reference in the live call
        # audio sampled at 48 kHz
        LIVE_CALL_ESR_TIME_START = extract["start"]
        LIVE_CALL_ESR_SAMPLE_START = int(LIVE_CALL_ESR_TIME_START * LIVE_CALL_SAMPLE_RATE) - \
                                     int( ( NUM_OF_SINC_INT_FILTER_TAPS - 1 ) / 2 )

        if PRINT_DEBUG_ON:

            print()
            print(f"LIVE_CALL_ESR_SAMPLE_START: {LIVE_CALL_ESR_SAMPLE_START:_}")

        else:

            pass

        # Compute the number of samples equivalent to the duration of the
        # extracted speech reference sampled at 48 kHz
        LIVE_CALL_ESR_TIME_DURATION = extract["duration"]
        LIVE_CALL_ESR_SAMPLE_DURATION = int(LIVE_CALL_ESR_TIME_DURATION * LIVE_CALL_SAMPLE_RATE)

        # Compute the sample index marking the end of the extracted speech reference
        # in the live call audio when sampled at 48 kHz
        LIVE_CALL_ESR_SAMPLE_END = (LIVE_CALL_ESR_SAMPLE_START + LIVE_CALL_ESR_SAMPLE_DURATION) + \
                                   int((NUM_OF_SINC_INT_FILTER_TAPS - 1) / 2)

        if PRINT_DEBUG_ON:

            print(f"LIVE_CALL_ESR_SAMPLE_END: {LIVE_CALL_ESR_SAMPLE_END:_}")

        else:

            pass

        # loop through list of sample offsets for each of the .WAV files
        esr_len = 0; esr_block_count = 0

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
        sinc_input = live_call_audio[LIVE_CALL_ESR_SAMPLE_START:LIVE_CALL_ESR_SAMPLE_END, 0]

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

            DET_ATTEMPT_2_START = speech_extracts_info_[2]['start']
            END_OF_DET_ATTEMPTS = speech_extracts_info_[3]
            ESR_DURATION = speech_extracts_info_[0]["duration"]

            # Construct end of detection attempt block count
            json_data = { "EODA_BLOCK_COUNT" : int( ( DET_ATTEMPT_2_START + ESR_DURATION + END_OF_DET_ATTEMPTS) / 2 * LIVE_CALL_BLOCKS_PER_SEC )}

            abbreviation = "".join(
                word[0] for word in call_event_type.name.split("_")
            ).lower()

            # Create a local variable to hold the filename of the JSON file
            eoda_block_count_fname = f"{abbreviation}_eoda_block_count.json"

            # Save the sod esr detection block limits to the JSON file
            with open(eoda_block_count_fname, "w") as file:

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
# Detectable Call Event - Start of Dialogue
#######################################################################

# noinspection DuplicatedCode
SOD_IS_ON = True
# SOD_IS_ON = not SOD_IS_ON

if SOD_IS_ON or ALL_ARE_ON:

    # Create a dictionary to hold the start and duration times of the three
    # speech extracts for the detectable call event Start of Dialogue for
    # both dialogue types.
    EXTRACT_0 = {"start": 1.439847, "duration": 0.250}
    EXTRACT_1 = {"start": 3.686723, "duration": 0.250}
    EXTRACT_2 = {"start": 6.384152, "duration": 0.250}
    END_OF_DETECTION = (EXTRACT_2["start"] * 2.0 - EXTRACT_1["start"] + EXTRACT_2["duration"])

    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DETECTION]

    dialogue_type = DialogueType.FER_OR_MER

    call_event_type = CallEventType.START_OF_DIALOGUE

    extract_speech(dialogue_type, call_event_type, speech_extracts_info)

else:

    pass

#######################################################################
# Detectable Call Event - Confirmation of Number
#######################################################################

# noinspection DuplicatedCode
CON_IS_ON = True
# CON_IS_ON = not CON_IS_ON

if CON_IS_ON or ALL_ARE_ON:

    # Create a dictionary to hold the start times and duration times of the three speech extracts
    EXTRACT_0 = {"start" : 37.982, "duration" : 0.250 }
    EXTRACT_1 = {"start" : 38.646, "duration" : 0.250}
    EXTRACT_2 = {"start" : 39.336, "duration" : 0.250}
    END_OF_DETECTION = (EXTRACT_2["start"] * 2.0 - EXTRACT_1["start"] + EXTRACT_2["duration"])

    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DETECTION]

    dialogue_type = DialogueType.FER_ONLY

    call_event_type = CallEventType.CONFIRMATION_OF_NUMBER

    extract_speech(dialogue_type, call_event_type, speech_extracts_info)

else:

    pass

#######################################################################
# Detectable Call Event - Confirmation of Entry
#######################################################################

# noinspection DuplicatedCode
COE_IS_ON = True
# COE_IS_ON = not COE_IS_ON

if COE_IS_ON or ALL_ARE_ON:

    # Create a dictionary to hold the start times and duration times of the three speech extracts
    EXTRACT_0 = {"start" : 53.266, "duration" : 0.250 }
    EXTRACT_1 = {"start" : 54.465, "duration" : 0.250}
    EXTRACT_2 = {"start" : 55.261, "duration" : 0.250}
    END_OF_DETECTION = (EXTRACT_2["start"] * 2.0 - EXTRACT_1["start"] + EXTRACT_2["duration"])

    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DETECTION]

    dialogue_type = DialogueType.FER_ONLY

    call_event_type = CallEventType.CONFIRMATION_OF_ENTRY

    extract_speech(dialogue_type, call_event_type, speech_extracts_info)

else:

    pass
