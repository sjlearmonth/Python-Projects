import sys
from wsgiref.simple_server import server_version

from matplotlib.pyplot import vlines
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
#  This program reads the full stereo 48kHz sampled NumPy float32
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
#  The three speech extracts are then filtered using fractional offset
#  sinc-interpolation the 48kHz live call audio to generate 10 versions of each
#  speech extract to mitigate where sampling of the live call audio takes place
#  at a sampling rate of 48kHz.
#
#  The filtered extracts are then filtered again using a 3.4kHz band-limited
#  linear-phase FIR filter to avoid antialiasing when later down-sampling to
#  8kHz and saved as .WAV files in three separate directories, one for each
#  detection attempt.
#
#####################################################################

class DialogueType(Enum):

    UNSPECIFIED = 0
    FREE_ENTRIES_REMAINING = 1
    MAX_ENTRIES_REACHED = 2

class CallEventType(Enum):

    UNSPECIFIED = 0
    START_OF_DIALOGUE = 1
    CONFIRMATION_OF_NUMBER = 2
    CONFIRMATION_OF_ENTRY = 3

PRINT_DEBUG_ON = True
PRINT_DEBUG_ON = not PRINT_DEBUG_ON

def compute_fract_off_sinc_intpol(audio_in_, frct_shft_):
    """
    Compute the fractional sinc interpolation of
    the input NumPy 1D array of audio samples.

    :param audio_in_:
    :param frct_shft_:
    :return: audio_out_
    """

    NUM_OF_FILTER_TAPS = 33

    delay = NUM_OF_FILTER_TAPS // 2

    # Symmetric filter positions
    n = np.arange(NUM_OF_FILTER_TAPS) - delay

    # Fractional sample advance
    h = np.sinc(n + frct_shft_)

    # Apply Hamming window
    h *= np.hamming(NUM_OF_FILTER_TAPS)

    # Normalize DC gain
    h /= np.sum(h)

    # Return only fully supported output samples
    audio_out_ = fftconvolve(audio_in_, h, mode="valid")

    return audio_out_.astype(np.float32)

def extract_speech(dialogue_type_: DialogueType,
                   call_event_type_: CallEventType,
                   speech_extracts_info_: list):
    """
    This function creates 3 sets of 10 extracted speech reference samples for
    each of the three detectable call events;

    1. Start of Dialogue
    2. Confirmation of Number
    3. Confirmation of Entry

    It saves extracted speech reference samples as sinc-interpolated, band-limited and
    down-sampled mono .WAV files.

    :param dialogue_type_:
    :param call_event_type_:
    :param speech_extracts_info_:
    :return: None
    """

    def update_json_file(filename_, block_count_, call_event_type_):

        if filename_.exists():

            with filename_.open("r", encoding="utf-8") as file:

                data = json.load(file)

        else:

            data = {}

        # Add or update the dictionary entry
        data[call_event_type_.name] = block_count_

        # Save the dictionary to the JSON file
        with filename_.open("w", encoding="utf-8") as file:

            json.dump(data, file, indent=4)

        return

    # Define the sampling rate used when recording the live call audio stream
    LIVE_CALL_SAMPLE_RATE = 48_000

    # Define the sampling rate of the Extracted Speech Reference used
    # for detection
    DET_ESR_SAMPLE_RATE = 8_000

    # Define the full pathname to the set fo 10 .WAV files for each 
    # detection attempt
    LIVE_CALL_AUDIO_DIR = Path(f"../full_dialogues") / Path(dialogue_type_.name)

    # Define the down-sampling rate of the Extracted Speech reference used for detection
    DOWN_SAMPLING_RATE = int(LIVE_CALL_SAMPLE_RATE / DET_ESR_SAMPLE_RATE)

    # Define the number of audio samples in a live call audio block 
    # passed in each audio callback
    LIVE_CALL_BLOCK_SIZE = 2_400

    # Define the number of blocks per second in the live call audio stream
    LIVE_CALL_BLOCKS_PER_SEC = int(LIVE_CALL_SAMPLE_RATE / LIVE_CALL_BLOCK_SIZE)

    # Define the number of filter taps for sinc interpolation
    NUM_OF_FILT_TAPS_SI = 33

    # Define the transient length after Sinc Interpolation
    SI_FILT_TRANS_LENGTH = int( NUM_OF_FILT_TAPS_SI // 2 )

    # Define the number of band-limiting filter taps
    NUM_OF_FILT_TAPS_BL = 127
    
    # Define the cutoff frequency for the band-limiting filter
    CUTOFF_FREQ_BL = 3_600

    # Define the filename of the recorded live call stereo audio .WAV file
    LIVE_CALL_AUDIO_FILENAME = f"{dialogue_type_.name}_TRIM.wav"

    # Define the full file path to the .WAV file
    LIVE_CALL_AUDIO_FULL_PATH_TO_FILE = LIVE_CALL_AUDIO_DIR / LIVE_CALL_AUDIO_FILENAME

    # Read the sample rate and stereo audio samples from the trimmed version of the .WAV file
    live_sample_rate, live_call_audio = read(LIVE_CALL_AUDIO_FULL_PATH_TO_FILE)

    # Generate FIR linear-phase low-pass filter co-efficients
    FIR_COEFFS = firwin(
        NUM_OF_FILT_TAPS_BL,
        CUTOFF_FREQ_BL,
        fs=LIVE_CALL_SAMPLE_RATE
    ).astype(np.float32)

    # Create denominator co-efficients for FIR filter implementation
    DENOM_COEFFS = np.array([1.0], dtype=np.float32)

    # Define the number of fractional offsets
    NUMBER_OF_FRACT_OFFSETS = 10

    # Define the number of Extracted Speech References to be created
    NUMBER_OF_EXTRACTS = len(speech_extracts_info_) - 1

    # Loop through list of extracts to be created
    for extract_index, extract in enumerate(speech_extracts_info_[:NUMBER_OF_EXTRACTS]):

        # Get the sample index in the live call audio marking the start of the extracted speech
        # reference in the live call audio stream
        LIVE_CALL_ESR_TIME_START = extract["start"]
        LIVE_CALL_ESR_SAMPLE_START = int(LIVE_CALL_ESR_TIME_START * LIVE_CALL_SAMPLE_RATE) - SI_FILT_TRANS_LENGTH

        # Compute the number of samples representing the duration of the
        # extracted speech reference in the live call audio stream
        LIVE_CALL_ESR_TIME_DURATION = extract["duration"]
        LIVE_CALL_ESR_SAMPLE_DURATION = int(LIVE_CALL_ESR_TIME_DURATION * LIVE_CALL_SAMPLE_RATE)

        # Compute the sample index for the end of the extracted speech reference
        # in the live call audio
        LIVE_CALL_ESR_SAMPLE_END = (LIVE_CALL_ESR_SAMPLE_START + LIVE_CALL_ESR_SAMPLE_DURATION) + SI_FILT_TRANS_LENGTH

        # Compute the sinc interpolated version of the live call esr for the left channel
        # only
        sinc_input = live_call_audio[LIVE_CALL_ESR_SAMPLE_START:LIVE_CALL_ESR_SAMPLE_END, 0]

        # Generate list of 10 fractional offsets, 0.0, 0.1, ..., 0.8, 0.9
        fract_offsets = [i / 10 for i in range(NUMBER_OF_FRACT_OFFSETS)]

        # Define the directory path where the .WAV files for each detection attempt will be stored
        call_event_dir = Path(dialogue_type.name.lower()) / call_event_type_.name.lower()

        # Define the directory path where the next set of 10 .WAV files will for the next
        # detection attempt
        next_speech_extract_dir = call_event_dir / Path(f"DETECTION_ATTEMPT_{extract_index}")

        # Create the directory
        next_speech_extract_dir.mkdir(parents=True, exist_ok=True)

        # Loop through the list of fractional offsets
        for offset in fract_offsets:

            # Perform fractional sinc interpolation of the extracted speech reference
            # from the live call audio stream
            sinc_output = compute_fract_off_sinc_intpol(sinc_input, offset)

            # Create initial state of filter taps for band-limited filtering
            filter_state = np.zeros(NUM_OF_FILT_TAPS_BL - 1, dtype=np.float32)

            # Initialize input for bandlimited filtering
            filter_input = sinc_output

            # Perform band-limited filtering of the sinc-interpolated output
            # noinspection PyTypeChecker
            filter_output, filter_state = lfilter(
                FIR_COEFFS,
                DENOM_COEFFS,
                filter_input,
                axis=0,
                zi=filter_state
            )

            # Get the Live Call Extracted Speech Reference after Sinc-Interpolation, Filtering and
            # Transient filter output Removed
            lc_esr_siftr = filter_output[(NUM_OF_FILT_TAPS_BL - 1):]

            # Down Sample
            esr_for_detection = lc_esr_siftr[::DOWN_SAMPLING_RATE]

            # Create full filename and filepath to the aew .WAV file
            ESR_FILENAME = f"SPEECH_EXTRACT_{extract_index}_{int(offset * 10)}.wav"
            ESR_FULL_PATH_TO_FILE = next_speech_extract_dir / ESR_FILENAME

            # Save the Extracted Speech Reference used for detection to .WAV file
            write(ESR_FULL_PATH_TO_FILE, DET_ESR_SAMPLE_RATE, esr_for_detection)

    # Construct JSON object from end of detection attempts block count
    eoda_block_count = int( speech_extracts_info_[-1] * LIVE_CALL_BLOCKS_PER_SEC )

    # Update the JSON file
    update_json_file(Path("eoda_block_counts.json"), eoda_block_count, call_event_type_)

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

    # Create the detectable call event type
    call_event_type = CallEventType.START_OF_DIALOGUE

    # Define the time from the start of audio in the live call
    # at which all detection attempts have to end.
    END_OF_DET_ATTS = 7.300

    # Create a dictionary to hold the start and duration times of the three
    # speech extracts to be used in making up to three detection attempts to detect
    # the call event Start of Dialogue in the dialogue type: Free Entries Remaining
    EXTRACT_0 = {"start": 0.500, "duration": 0.250}
    EXTRACT_1 = {"start": 4.780, "duration": 0.250}
    EXTRACT_2 = {"start": 7.000, "duration": 0.250}

    # Create the list of speech extract reference dictionaries
    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DET_ATTS]

    # Set dialogue type to Free Entries Remaining
    dialogue_type = DialogueType.FREE_ENTRIES_REMAINING

    # Generate extracted speech reference samples for detection of the call
    # event type: Start of Dialogue in the Dialogue Type: Free Entries Remaining.
    extract_speech( dialogue_type, call_event_type, speech_extracts_info)

    # Create a dictionary to hold the start and duration times of the three
    # speech extracts to be used in making up to three detection attempts to detect
    # the call event Start of Dialogue in the dialogue type: Max Entries Reached
    EXTRACT_0 = {"start": 0.550, "duration": 0.250}
    EXTRACT_1 = {"start": 3.690, "duration": 0.250}
    EXTRACT_2 = {"start": 6.400, "duration": 0.250}

    # Create the list of speech extract reference dictionaries
    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DET_ATTS]

    # Set dialogue type to Max Entries Reached
    dialogue_type = DialogueType.MAX_ENTRIES_REACHED

    # Generate extracted speech reference samples for detection of the call
    # event type: Start of Dialogue in the Dialogue Type: Max Entries Reached.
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

    # Create the detectable call event type
    call_event_type = CallEventType.CONFIRMATION_OF_NUMBER

    # Define the time from the start of audio in the live call
    # at which all detection attempts have to end.
    END_OF_DET_ATTS = 41.130

    # Create a dictionary to hold the start and duration times of the three
    # speech extracts to be used in making up to three detection attempts to detect
    # the call event Confirmation of Entry in the dialogue type: Free Entries Remaining
    EXTRACT_0 = {"start" : 37.890, "duration" : 0.250}
    EXTRACT_1 = {"start" : 38.590, "duration" : 0.250}
    EXTRACT_2 = {"start" : 40.110, "duration" : 0.250}

    # Create the list of speech extract reference dictionaries
    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DET_ATTS]

    # Set dialogue type to Free Entries Remaining
    dialogue_type = DialogueType.FREE_ENTRIES_REMAINING

    # Generate extracted speech reference samples for detection of the
    # call event type: Confirmation of Number in the dialogue type:
    # Free Entries Remaining.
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

    # Create the detectable call event type
    call_event_type = CallEventType.CONFIRMATION_OF_ENTRY

    # Define the time from the start of audio in the live call
    # at which all detection attempts have to end.
    END_OF_DET_ATTS = 47.620

    # Create a dictionary to hold the start times and duration times of the three speech extracts
    EXTRACT_0 = {"start" : 43.680, "duration" : 0.250 }
    EXTRACT_1 = {"start" : 45.170, "duration" : 0.250}
    EXTRACT_2 = {"start" : 47.000, "duration" : 0.250}

    # Create the list of speech extract reference dictionaries
    speech_extracts_info = [EXTRACT_0, EXTRACT_1, EXTRACT_2, END_OF_DET_ATTS]

    # Set dialogue type to Free Entries Remaining
    dialogue_type = DialogueType.FREE_ENTRIES_REMAINING

    # Generate extracted speech reference samples for detection of the
    # call event type: Confirmation of Entry in the dialogue type:
    # Max Entries Reached.
    extract_speech(dialogue_type, call_event_type, speech_extracts_info)

else:

    pass
