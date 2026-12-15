from enum import Enum
from pathlib import Path
from scipy.io import wavfile
import numpy as np
import threading, json
from scipy.signal import lfilter, firwin
from numpy.typing import NDArray

print_lock = threading.Lock()

class LiveCallDialogueType(Enum):

    UNDETERMINED = 0
    FREE_ENTRIES_REMAINING = 1
    MAX_ENTRIES_REACHED = 2

class LiveCallState(Enum):

    UNDETERMINED = 0
    ACTIVE_CLEAR = 1
    ACTIVE_DISTORTED = 2
    TERMINATED = 3

class LiveCallEventType(Enum):

    UNDETERMINED = 0
    START_OF_DIALOGUE = 1
    CONFIRMATION_OF_NUMBER = 2
    CONFIRMATION_OF_ENTRY = 3

class LiveCallEntryState(Enum):
    
    PENDING = 0
    ENGAGED = 1
    WAITING = 2

class DetectionState(Enum):

    UNDETERMINED = 0
    UNDETECTED = 1
    DETECTED = 2

class CompetitionDialler:

    ##########################################
    # Class attributes
    ##########################################

    # Create the class attribute to hold the relative file path to the directory
    # where the .WAV files are located for each of the Extracted Speech Reference
    # audio extracts for the LiveCallDialogueType: FREE_ENTRIES_REMAINING and the
    # LiveCallEventType: START_OF_DIALOGUE heard when listening to the start of the
    # competition call when there are still free telephone entries remaining in
    # this round of the competition.
    FER_SOD_ESR_DIR = Path("../Master/resources/call_event_detection/free_entries_remaining/start_of_dialogue")

    # Create the class attribute to hold the relative file path to the directory
    # where the .WAV files are located for each of the Extracted Speech Reference
    # audio extracts for the LiveCallDialogueType: FREE_ENTRIES_REMAINING and the
    # LiveCallEventType: CONFIRMATION_OF_NUMBER heard when listening to the part of
    # the competition call when the caller is invited to confirm that the number
    # detected is their own number by pressing one on their keypad.
    FER_CON_ESR_DIR = Path("../Master/resources/call_event_detection/free_entries_remaining/confirmation_of_number")

    # Create the class attribute to hold the relative file path to the directory
    # where the .WAV files are located for each of the Extracted Speech Reference
    # audio extracts for the LiveCallDialogueType: FREE_ENTRIES_REMAINING and the
    # LiveCallEventType: CONFIRMATION_OF_ENTRY heard when listening to the part of
    # the competition call when the caller is told that their entry in the
    # competition has been confirmed.
    FER_COE_ESR_DIR = Path("../Master/resources/call_event_detection/free_entries_remaining/confirmation_of_entry")

    # Create the class attribute to hold the relative file path to the directory
    # where the .WAV files are located for each of the Extracted Speech Reference
    # audio extracts for the LiveCallDialogueType: MAX_ENTRIES_REACHED and the
    # LiveCallEventType: START_OF_DIALOGUE heard when listening to the start of the
    # competition call when the caller is informed that they have reached the maximum
    # number of entries permitted in this round of the competition.
    MER_SOD_ESR_DIR = Path("../Master/resources/call_event_detection/max_entries_reached/start_of_dialogue")

    # Create a class attribute Path object identifying the file path
    # location of the JSON file holding the detection block limit values
    # for the call detection event type - start of detection.
    SOD_ESR_DET_BL_JSON_FILE = Path("../Master/resources/call_event_detection/sod_esr_det_block_limits.json")

    # Create a class attribute Path object identifying the file path
    # location of the JSON file holding the detection block limit values
    # for the call detection event type - confirmation of number.
    CON_ESR_DET_BL_JSON_FILE = Path(
        "../Master/resources/call_event_detection/con_esr_det_block_limits.json")

    # Create a class attribute Path object identifying the file path
    # location of the JSON file holding the detection block limit values
    # for the call detection event type - confirmation of number.
    COE_ESR_DET_BL_JSON_FILE = Path(
        "../Master/resources/call_event_detection/coe_esr_det_block_limits.json")

    # Create a class attribute to hold the nuber of extracted speech
    # extracts (esr) for each LiveCallEventType
    NUM_OF_EXTRACTED_SPEECH_SAMPLES = 3

    # Create a class attribute to hold the live call block size
    LIVE_CALL_BLOCK_SIZE = 2_400

    # Create a class attribute to hold the live call sample rate
    LIVE_CALL_SAMPLE_RATE = 48_000

    # Define the maximum length of time in seconds that should be
    # allowed for Extracted Speech Reference detection in the Live
    # Call Audio
    LIVE_CALL_SOD_TIME_LIMIT = 12.0

    MAX_SOD_DET_BLOCK_COUNT = int( ( LIVE_CALL_SOD_TIME_LIMIT * LIVE_CALL_SAMPLE_RATE) / LIVE_CALL_BLOCK_SIZE )

    # Create a class attribute to hold the number of blocks per extracted speech extract
    BLOCKS_PER_ESR = 5

    # Define the constants for the low-pass linear-phase response
    # FIR filter
    NUM_OF_FILTER_TAPS = 127
    CUTOFF_FREQ = 3_600
    LIVE_CALL_SAMPLE_RATE = 48_000

    # Create FIR filter co-efficients
    FIR_COEFFS = firwin(
        NUM_OF_FILTER_TAPS,
        CUTOFF_FREQ,
        fs=LIVE_CALL_SAMPLE_RATE
    ).astype(np.float32)

    # Create denominator coefficient for FIR filter
    DENOM_COEFFS = np.array([1.0], dtype=np.float32)

    DOWN_SAMPLING_RATE = 6

    ESR_BLOCK_SIZE = int( LIVE_CALL_BLOCK_SIZE / DOWN_SAMPLING_RATE )

    LIVE_CALL_AUDIO_THRESHOLD = np.float32(0.001)

    SKIP_STEP = 40

    SOD_ESR_DET_BLOCK_MARGIN = 30

    def __init__(self) -> None:

        ##########################################
        # Instance attributes
        ##########################################

        # Create synchronization events
        self.block_buffer_is_full = threading.Event()

        self.ready_for_next_block = threading.Event()

        self.live_call_block_buffer: NDArray[np.float32] = np.empty((self.LIVE_CALL_BLOCK_SIZE, 2), dtype=np.float32)

        self.live_call_history_buffer: NDArray[np.float32] = np.empty(0, dtype=np.float32)

        self.blackhole_output_block_count = 0

        self.live_call_audio_block_count = 0

        self.dialogue_identity = LiveCallDialogueType.UNDETERMINED

        self.call_event_identity = LiveCallEventType.START_OF_DIALOGUE

        self.live_call_status = LiveCallState.ACTIVE_CLEAR

        ################################################################
        # FREE_ENTRIES_REMAINING - FER and START_OF_DETECTION - SOD    #
        ################################################################
        # Define a dictionary of extracted speech references with keys;
        #
        #  SPEECH_EXTRACT_0
        #  SPEECH_EXTRACT_1
        #  SPEECH_EXTRACT_2
        #
        # Each key has a corresponding value which is another Python Dictionary
        # with keys and values;
        #
        #  KEY                                              VALUE
        #
        #  issi_esr_audio_arrays (inter-sample sinc-        a Python List of 10 NumPy 1D arrays
        #  interpolated extracted speech reference
        #  audio arrays
        #
        #  esr_det_block_limit (extracted speech            a Python integer
        #  reference detection block limit)
        #
        # The dialogue type is:
        #
        # Free Entries Remaining (fer)
        #
        # and the call event type:
        #
        # Start of Dialogue (sod).
        #
        self.fer_sod_esr_det_info = self.fetch_extracts(self.FER_SOD_ESR_DIR, self.SOD_ESR_DET_BL_JSON_FILE)

        # Define dictionary of Extracted Speech Reference arrays for the
        # dialogue type: Free Entries Remaining (fer) and call event type
        # Confirmation of Number (con)
        self.fer_con_esr_det_info = self.fetch_extracts(self.FER_CON_ESR_DIR, self.CON_ESR_DET_BL_JSON_FILE)

        # Define dictionary of Extracted Speech Reference arrays for the
        # dialogue type: Free Entries Remaining (fer) and call event type
        # Confirmation of Entry (coE)
        self.fer_coe_esr_det_info = self.fetch_extracts(self.FER_COE_ESR_DIR,
                                                        self.COE_ESR_DET_BL_JSON_FILE)

        ################################################################
        # MAX_ENTRIES_REACHED - MER and START_OF_DETECTION - SOD
        ################################################################
        # As for FER above but dialogue type: Max Entries Reached (mer)
        # and call event detection type, Start of Dialogue (sod).
        self.mer_sod_esr_det_info = self.fetch_extracts(self.MER_SOD_ESR_DIR, self.SOD_ESR_DET_BL_JSON_FILE)

        # Create an instance attribute to hold the length of the extracted speech
        # reference (esr)
        self.issi_esr_length = len(self.fer_sod_esr_det_info["DETECTION_ATTEMPT_0"]["issi_esr_audio_arrays"][0])


        self.initial_blocks_loaded = False

        self.subsequent_block_loaded = False

        self.blocks_per_esr = 5

        self.sufficient_live_audio_is_available = False

        self.filter_state = np.zeros(self.NUM_OF_FILTER_TAPS - 1 , dtype=np.float32)

        self.filter_start = True

        self.esr_is_not_detected = True

        self.esr_is_detected = False

        self.esr_update_buffer: NDArray[np.float32] = np.empty(0, dtype=np.float32)

        self.live_call_has_started = False

        self.esr_detection_buffer_is_sufficient = False
        
        self.detection_status = DetectionState.UNDETERMINED
        
        self.speech_extract = ""

        self.esr_dir_index = 0

        self.DETECTION_BLOCK_ENDS = []

        # Create worker thread
        self.worker_thread = threading.Thread(target=self.make_free_telephone_entries)

        # Start the worker
        self.worker_thread.start()

        ##########################################
        # Instance Constructor Method
        ##########################################

        return

    def make_free_telephone_entries(self):

        while self.live_call_status is LiveCallState.ACTIVE_CLEAR:

            self.block_buffer_is_full.wait()

            self.block_buffer_is_full.clear()

            self.blackhole_output_block_count += 1

            if self.live_call_has_started:

                # Prepare the filter input from the contents of the live call
                # history buffer
                filter_input = self.prepare_filter_input()

                if self.sufficient_live_audio_is_available:

                    # Compute the filter output from the filter input
                    filter_output = self.compute_filter_output(filter_input)

                    # Call the function to update the esr update buffer from
                    # the filter output
                    self.prepare_esr_update_buffer(filter_output)

                    # Create a copy of the Extracted Speech Reference buffer
                    # for esr detection
                    esr_detection_buffer = self.esr_update_buffer.copy()

                    self.esr_detection_buffer_is_sufficient = True

                    # Loop until live history buffer needs to be refilled
                    while self.sufficient_live_audio_is_available and \
                          self.live_call_status is LiveCallState.ACTIVE_CLEAR:

                        # Get the next detection candidate
                        next_det_buffer = esr_detection_buffer[:self.esr_length].copy()

                        if self.call_event_identity == LiveCallEventType.START_OF_DIALOGUE:


                            # TEMPORARY commenting-out to make code run
                            self.dialogue_identity, self.speech_extract = self.identify_dialogue(next_det_buffer, )
                            pass

                        else:

                            pass

                        if self.dialogue_identity is LiveCallDialogueType.UNDETERMINED:

                            esr_detection_buffer = esr_detection_buffer[1:]

                            if len(esr_detection_buffer) < self.esr_length:

                                self.sufficient_live_audio_is_available = False

                            else:

                                pass

                        elif self.dialogue_identity is LiveCallDialogueType.FREE_ENTRIES_REMAINING:
                        # elif self.dialogue_identity is LiveCallDialogueType.MAX_ENTRIES_REACHED:

                            self.live_call_status = LiveCallState.TERMINATED

                            with print_lock:

                                print(f"self.blackhole_output_block_count: {self.blackhole_output_block_count }")
                                print(f"self.live_call_block_count: {self.live_call_audio_block_count}")

                        else:

                            pass

                else:

                    pass

            else:

                # Has valid live call audio been detected?
                if np.any(np.abs(self.live_call_block_buffer) > self.LIVE_CALL_AUDIO_THRESHOLD):

                    # Yes, so indicate it
                    self.live_call_has_started = True

                else:

                    # No, so keep waiting for the live call audio to start
                    pass

            # Signal completion
            self.ready_for_next_block.set()

        return

    def prepare_filter_input(self):

        self.live_call_history_buffer = np.append(self.live_call_history_buffer, self.live_call_block_buffer[:, 0])

        self.live_call_audio_block_count += 1

        self.subsequent_block_loaded = False

        # Determine the number of blocks in each extracted speech reference
        if self.call_event_identity == LiveCallEventType.START_OF_DIALOGUE:

            self.blocks_per_esr = self.BLOCKS_PER_ESR

        else:

            self.blocks_per_esr = 0

        filter_input = np.empty(0, dtype=np.float32)

        # Does the live history buffer contain enough live call
        # blocks (7 blocks) to load to start filtering?
        if len(self.live_call_history_buffer) == (self.blocks_per_esr + 2) * self.LIVE_CALL_BLOCK_SIZE:

            # Yes, copy the live history buffer for filtering
            filter_input = self.live_call_history_buffer.copy()

            self.live_call_history_buffer: NDArray[np.float32] = np.empty(0, dtype=np.float32)

            # Indicate that the initial load has been completed
            self.initial_blocks_loaded = True

        # No, does the live history buffer contain the next block and the
        # initial load has taken place?
        elif len(self.live_call_history_buffer) == self.LIVE_CALL_BLOCK_SIZE and self.initial_blocks_loaded:

            # Prepend the group delay samples to the live history buffer for filtering
            filter_input = self.live_call_history_buffer.copy()

            self.live_call_history_buffer: NDArray[np.float32] = np.empty(0, dtype=np.float32)

            # Indicate that a subsequent load has been completed
            self.subsequent_block_loaded = True

        if self.initial_blocks_loaded or self.subsequent_block_loaded:

            self.sufficient_live_audio_is_available = True

        # No, so save the live history buffer to continue building for the
        # initial load
        else:

            pass

        return filter_input

    def compute_filter_output(self, filter_input):

        # noinspection PyTypeChecker
        filter_output, self.filter_state = lfilter(
            self.FIR_COEFFS,
            self.DENOM_COEFFS,
            filter_input,
            axis=0,
            zi=self.filter_state
        )

        if self.filter_start:

            filtered_output = filter_output[self.NUM_OF_FILTER_TAPS - 1:]

            self.filter_start = False

        else:

            filtered_output = filter_output

        filtered_output_ds = filtered_output[::self.DOWN_SAMPLING_RATE]

        return filtered_output_ds

    def prepare_esr_update_buffer(self, filter_output):

        subsequent_block_not_loaded = not self.subsequent_block_loaded

        # Is this filter output from the initial live call blocks
        if self.initial_blocks_loaded and subsequent_block_not_loaded:

            # Yes, so select only the latest filtered and down-sampled
            # blocks
            self.esr_update_buffer = filter_output[-( ( self.blocks_per_esr + 1 ) * self.ESR_BLOCK_SIZE):].copy()

        # No, so append next subsequent block to aew detection buffer
        elif self.initial_blocks_loaded and self.subsequent_block_loaded:

            # Remove the oldest block from aew detection buffer to make room for
            # the next subsequent block

            self.esr_update_buffer = self.esr_update_buffer[self.ESR_BLOCK_SIZE:]

            # Append filter output to previous filtered blocks
            self.esr_update_buffer = np.concatenate((self.esr_update_buffer, filter_output), dtype=np.float32)

        else:

            pass

        return

    def identify_dialogue( self, detection_buffer: NDArray[np.float32]):
        """
        The purpose of this instance method is to determine which of the two competition
        dialogues is being heard by the caller when the competition line if first dialed.
        It does this by attempting to detect which one of the two ESRs are being heard at
        the start of the call.

        The method attempts to detect either ESR until the live call audio block count
        reaches the block count limit allowed before the method assumes they audio in
        the call is too distorted or corrupt and detection of the ESRs is abandoned and
        an alternative two ESRs can be tried to be detected instead in the next call
        of the method.

        If either ESR is detected then the method returns with the dialogue type. If neither
        of the first pair are detected, due to maybe a bad connection or line, then
        the method returns with the dialogue type set to UNDETERMINED. If one of the
        ESRs are detected then the dialogue type is returned.

        The method is called everytime the esr detection buffer is updated with a new
        live call block.

        :param detection_buffer:

        :return: dialogue_type, live_call_status
        """

        # Create a local variable to hold the live call dialogue type
        dialogue_identity: LiveCallDialogueType = LiveCallDialogueType.UNDETERMINED

        # Create a local variable to hold the live call status
        live_call_status: LiveCallState = LiveCallState.UNDETERMINED
        
        # Create a local variable to hold the detection status
        detection_status: DetectionState = DetectionState.UNDETERMINED

        # Create local array to hold the skipped version of the esr detection array
        skipped_esr_det_array = detection_buffer[::self.SKIP_STEP].copy()

        # Fetch next sod esr directory name, "SPEECH_EXTRACT_0", etc
        esr_dir_name = self.SPEECH_EXTRACT_DIR_NAMES[self.esr_dir_index]

        # Fetch next 2D array of fer sod esr arrays
        next_fer_2d_array = self.fer_sod_esr_arrays[esr_dir_name]

        # Fetch next 2D array of mer sod esr arrays
        next_mer_2d_array = self.mer_sod_esr_arrays[esr_dir_name]

        dialogue_identity_not_determined = True

        # Set the detection block end

        # TEMPORARY declaration to make code run
        esr_dir_index = 0

        sod_esr_det_block_end = self.DETECTION_BLOCK_ENDS[esr_dir_index]

        while True:
        # while (dialogue_identity_not_determined and
        #        self.sod_esr_det_block_start <= esr_block_count <= self.sod_esr_det_block_end):

            intpol_offset_esr_count = 0

            while intpol_offset_esr_count < self.num_of_esr_arrays:

                fer_esr_array = next_fer_2d_array[intpol_offset_esr_count]

                next_skipped_fer_esr = fer_esr_array[::self.SKIP_STEP].copy()

                mer_esr_array = next_mer_2d_array[intpol_offset_esr_count]

                next_skipped_mer_esr = mer_esr_array[::self.SKIP_STEP].copy()

                while (detection_status is DetectionState.UNDETECTED and
                       len(skipped_esr_det_array) > self.esr_length - 1):

                    detection_status = self.attempt_single_detection(next_skipped_fer_esr, skipped_esr_det_array)

                    if detection_status is DetectionState.UNDETECTED:

                        detection_status = self.attempt_single_detection(next_skipped_mer_esr, skipped_esr_det_array)

                        if detection_status is DetectionState.UNDETECTED:

                            skipped_esr_det_array = skipped_esr_det_array[1:]

                        elif detection_status is DetectionState.DETECTED:

                            dialogue_identity = LiveCallDialogueType.FREE_ENTRIES_REMAINING

                            live_call_status = LiveCallState.ACTIVE_CLEAR

                        else:

                            pass

                    elif detection_status is DetectionState.DETECTED:

                            dialogue_identity = LiveCallDialogueType.MAX_ENTRIES_REACHED

                            live_call_status = LiveCallState.ACTIVE_CLEAR

                    else:

                        pass


                if detection_status is DetectionState.UNDETECTED:

                    intpol_offset_esr_count += 1

                else:

                    dialogue_identity_not_determined = False

                    # TEMPORARY declaration to make code run
                    esr_block_count = 0

                    # Increment the block count
                    esr_block_count += 1

        return dialogue_identity, live_call_status


    @staticmethod
    def attempt_single_detection(esr_ref, esr_cand):

        MIN_ABS_THRESHOLD   = np.float32(5e-2)

        DETECTION_THRESHOLD = np.float32(1e-3)

        below_detection_threshold = False

        samples_mismatch_in_sign = False

        no_common_indices = False

        ratios_are_equal = False

        esr_detection_status = DetectionState.UNDETERMINED

        # Check if the detection candidate array is near all zeros meaning there
        # can never be an extracted reference sample in the live call audio
        if np.all( np.abs(esr_cand) < MIN_ABS_THRESHOLD ):

            below_detection_threshold = True

        else:

            # Check to see if there are any corresponding samples from each
            # array that are opposite in sign
            if np.any( ((esr_ref > 0)  &  (esr_cand < 0)) |
                       ((esr_ref < 0)  &  (esr_cand > 0)) ):

                samples_mismatch_in_sign = True

            else:

                # Select indices where both arrays contain only positive values
                pos_mask = (esr_ref > 0) & (esr_cand >=  MIN_ABS_THRESHOLD)
                neg_mask = (esr_ref < 0) & (esr_cand <= -MIN_ABS_THRESHOLD)

                # Check if there are no positive-valued or negative-valued
                # samples at corresponding indices
                if not ( np.any(pos_mask) and np.any(neg_mask) ):

                    no_common_indices = True

                else:

                    # Compute the amplitude ratios between corresponding positive-valued
                    # audio samples in each audio array to determine if the audio arrays
                    # are just scaled versions of each other
                    pos_amp_ratios = esr_ref[pos_mask] / esr_cand[pos_mask]

                    # Compute the amplitude ratios between corresponding negative-valued
                    # audio samples in each audio array to determine if the audio arrays
                    # are just scaled versions of each other
                    neg_amp_ratios = esr_ref[neg_mask] / esr_cand[neg_mask]

                    # Concatenate both positive and negative amplitude ratios
                    all_amp_ratios: NDArray[np.float32] = np.concatenate( (pos_amp_ratios, neg_amp_ratios) )

                    # Compute the minimum and maximum amplitude ratios
                    min_ratio = np.min(all_amp_ratios)
                    max_ratio = np.max(all_amp_ratios)

                    # Check if all amplitude ratios are within relative tolerance
                    ratios_are_equal = (
                            max_ratio - min_ratio
                            <= DETECTION_THRESHOLD * min_ratio
                    )

        if below_detection_threshold:

            esr_detection_status = DetectionState.UNDETERMINED

        elif samples_mismatch_in_sign or no_common_indices:

            esr_detection_status = DetectionState.UNDETECTED

        elif ratios_are_equal:

            esr_detection_status = DetectionState.DETECTED

        else:

            pass

        return esr_detection_status

    @staticmethod
    def fetch_extracts(parent_dir: Path, json_file: Path):
        """
        This instance method creates a Python dictionary called
        extracts with three keys and three values.

        Each key corresponds to one of the three detection attempts
        used to detect a call event detection type during the live call.

        Each value is another Python dictionary with two keys. One
        key is used to refer to a Python list of 10 items, where
        each item is a NumPy 1D array of inter-sample sinc-interpolated
        extracted speech reference audio samples. The other key is an
        integer equal to the detection block limit for the above call
        event detection type.

        The parameter parent_dir is a Path object identifying the
        file path location to the .WAV files containing the
        inter-sample sinc-interpolated extracted speech reference
        audio samples for a specific call event detection type.

        The parameter json_file is a Path object identifying the
        file path location of the JSON file containing the three
        block limit values for each of the three detection attempts
        for the call event detection type.

        :param parent_dir:
        :param json_file:
        :return: extracts
        """

        # Create a local Python dictionary
        extracts = {}

        # Open the JSON file containing detection block limits
        with open(json_file, "r") as file:

            # Read the JSON file
            json_data = json.load(file)

        # Loop though all .WAV files in the next directory
        for extracts_dir in sorted(parent_dir.iterdir()):

            # Is the next item something other than a directory?
            if not extracts_dir.is_dir():

                # Yes, so skip to the next item found
                continue

            else:

                # No, it's a directory, so fetch the next block limit value
                next_det_block_limit = json_data[extracts_dir.name]

                # Create the next directory key
                extracts[extracts_dir.name] = { "issi_esr_audio_arrays": [],
                                                "esr_det_block_limit": next_det_block_limit }

                # Fetch the filenames of the .WAV files
                wav_files = sorted(extracts_dir.glob("*.wav"))

                # Loop through the .WAV files
                for wav_file in wav_files:

                    # Read the next NumPy 1D array of audio samples
                    _, audio_samples = wavfile.read(wav_file)

                    # Append the next NumPy 1D array of audio samples
                    extracts[extracts_dir.name]["issi_esr_audio_arrays"].append(audio_samples)

        # Return with the complete dictionary
        return extracts
