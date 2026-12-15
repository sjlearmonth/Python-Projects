from pathlib import Path
from scipy.io import wavfile
import numpy as np
import numpy.typing as npt
from scipy.signal import lfilter, firwin
import json


# Define the class to detect the occurrence of an action event
class ActionEventDetector:

    ##########################################
    # Class attributes
    ##########################################

    # Create the class attribute to hold the relative file path to the directory
    # where the .WAV files are located for each of the Action Event Words of each
    # Action Event that can occur while listening to the dialogue when there
    # are still free telephone entries remaining in this competition round.
    FER_AEW_RESOURCE_PATHS = {"start_of_dialogue"   : "../Master/resources/aew_detection/"
                                                      "free_entries_remaining/"
                                                      "start_of_dialogue/",
                              "number_confirmation" : "../Master/resources/aew_detection/"
                                                      "free_entries_remaining/"
                                                      "number_confirmation/",
                              "entry_confirmation"  : "../Master/resources/aew_detection/"
                                                      "free_entries_remaining/"
                                                      "entry_confirmation/"}

    # Create the class attribute where the JSON file is located which holds
    # the Maximum Allowed Block Count Limit Values (MABCLVS) for AEW Detection
    # indicating the point in the live call dialogue by which the Action
    # Event Word should have been heard when there are still free telephone
    # entries remaining in this round of the competition.
    FER_BLOCK_LIMITS_JSON_FILE: str = "../Master/resources/aew_detection/free_entries_remaining/final_exp_block_counts.json"

    # Create the class attribute to hold the relative file path to the directory
    # where the .WAV files are located for each of the Action Event Words of all
    # possible Action Events that can be passed

    # Create the class attribute to hold the relative file path to the directory
    # where the .WAV files are located for each of the Action Event Words of the
    # Action Event that can occur while listening to the dialogue when the maximum
    # number of permitted free telephone entries has been reached in this competition
    # round.
    MER_AEW_RESOURCE_PATHS = {"end_of_round_confirmation" : "../Master/resources/aew_detection/"
                                                           "maximum_entries_reached/"
                                                           "end_of_round_confirmation/"}

    # Create the class attribute where the JSON file is located which holds
    # the Maximum Allowed Block Limit Count Values (MABCLVS) for AEW Detection
    # indicating the point in the live call dialogue by which the Action
    # Event Word should have been heard when the caller has reached the
    # maximum number of free telephone entries permitted in this round of
    # the competition.
    MER_BLOCK_LIMITS_JSON_FILE = "../Master/resources/aew_detection/maxiumum_entries_reached/final_exp_block_counts.json"

    # Create a class attribute specifying the block size of the number of
    # stereo live call audio samples passed to the audio callback function.
    LIVE_CALL_BLOCK_SIZE = 2_400

    # Create a class attribute specifying the rate at which the live call audio
    # is down-sampled from 48KHz to 8KHz.
    DOWN_SAMPLING_RATE = 6

    # Create a class attribute specifying the number of inter-sample offsets
    # where sinc-interpolated versions of the live call audio are generated
    NUM_OF_SUBSAMPLE_OFFSETS = 10

    # Create a class attribute specifying the number of filter taps of the
    # low-pass linear-phase FIR filter to perform band-limiting filtering
    # of the live call audio with a cut-off frequency of 3.6KHz
    NUM_OF_FILTER_TAPS = 127

    # Create a class attribute specifying a cut-off frequency for the
    # low-pass linear-phase FIR filter.
    CUTOFF_FREQ = 3_600

    # Create a class attribute specifying the sampling rate of the live
    # call audio
    LIVE_CALL_SAMPLE_RATE = 48_000

    # Create a class attribute specifying the sampling rate of the
    # down-sampled live call audio.
    AEW_DET_SAMPLE_RATE = int(LIVE_CALL_SAMPLE_RATE / DOWN_SAMPLING_RATE)

    # Create a class attribute specifying the denominator co-efficients
    # of the low-pass linear-phase FIR filter.
    DENOM_COEFFS: npt.NDArray[np.float32] = np.array([1.0], dtype=np.float32)

    def __init__(self, action_event=None, identify_dialogue=False):
        """
        Define the class constructor

        :param action_event:
        """

        ##########################################
        # Instance attributes
        ##########################################

        # Create an instance attribute to hold the live call stereo audio
        # samples passed from the audio callback function.
        self.indata_buffer: npt.NDArray[np.float32] = np.empty((0, 0), dtype=np.float32)

        # Create an instance variable to hold the live call block count
        self.live_call_block_count = 0

        # Create an instance attribute specifying the number of whole
        # Action Event Word blocks in an Action Event Word reference
        self.blocks_per_aew = None

        # Create an instance attribute holding the Boolean state of Action
        # Event Word detection.
        self.aew_is_detected = False

        # Create an instance attribute holding the Boolean state of Action
        # Event Word non-detection.
        self.aew_is_not_detected = True

        # Create an instance attribute specifying a buffer to hold the
        # short-term history of live call audio samples passed from the
        # audio callback function via the instance buffer attribute
        # self.indata_buffer above.
        self.live_history_buffer: npt.NDArray[np.float32] = np.empty(0, dtype=np.float32)

        # Create an instance attribute holding the Boolean state of when
        # all initial blocks have been loaded.
        self.initial_blocks_loaded = False

        # Create an instance attribute holding the Boolean state of when
        # all initial blocks have been loaded.
        self.subsequent_block_loaded = False

        # Create an instance attribute holding the Boolean state of when
        # the live history buffer is ready.
        self.live_history_buffer_is_ready = False

        # Create an instance attribute holding the Boolean state of the
        # start of the FIR filtering.
        self.filter_start = True

        # Create an instance attribute to hold the state of the FIL filter
        self.filter_state: npt.NDArray[np.float32] = np.zeros(self.NUM_OF_FILTER_TAPS - 1 , dtype=np.float32)

        # Create an empty 1D array to hold list of aew audio reference arrays
        self.aew_audio_refs = {}

        # Create an empty dictionary to hold the batch of 10 .WAC files for
        # each Action Event Word in the current Action Event
        self.aew_audio_config = {}

        # Create and instance attribute to fold the length of an
        # Action Event Word reference
        self.aew_audio_length = 0

        # Create an instance attribute to hold the number of audio samples
        # in an Action Event Word block.
        self.aew_block_size = 0

        # Create an instance attribute to hold the Maximum Allowed Block Count
        # Limit (MABCLV) for Action Event Word detection.
        self.mabclv_for_aew_det = 0

        # Create empty dictionary to hold the Action Event Words with
        # keys corresponding to the order in which they will appear
        # in the live call audio
        self.aew_sorted = {}

        self.indata_buffer_is_not_ready = True

        ##########################################
        # Constructor Code
        ##########################################

        # Determine the dialogue being played
        identified_dialogue = "free_entries_remaining"
        event_action_res_path = ""

        if identified_dialogue == "free_entries_remaining":

            event_action_res_path = self.FER_AEW_RESOURCE_PATHS[action_event]

        elif identified_dialogue == "maximum_entries_reached":

            event_action_res_path = self.MER_AEW_RESOURCE_PATHS[action_event]

        else:

            print(f"Error: Resource Path for the identified dialogue: {identified_dialogue} does not exist")

        # Read the .WAV audio files for the current Action Event Word
        parent_directory = Path(event_action_res_path)

        for directory in sorted(parent_directory.iterdir()):

            if not directory.is_dir():
                continue

            wav_files = sorted(directory.glob("*.wav"))

            audio_arrays = []

            for wav_file in wav_files:

                sample_rate, audio_samples = wavfile.read(wav_file)

                audio_arrays.append(audio_samples)

            if audio_arrays:

                self.aew_audio_refs[directory.name] = np.stack(audio_arrays)

            else:

                pass

        aew_resource_path = Path()

        json_file = Path()

        if action_event in self.FER_AEW_RESOURCE_PATHS:

            aew_resource_path = Path(self.FER_AEW_RESOURCE_PATHS[action_event])

            json_file = Path(self.FER_BLOCK_LIMITS_JSON_FILE)

        elif action_event in self.MER_AEW_RESOURCE_PATHS:

            aew_resource_path = Path(self.MER_AEW_RESOURCE_PATHS[action_event])

            json_file = Path(self.MER_BLOCK_LIMITS_JSON_FILE)

        else:

            pass

        # Read the JSON file containing the maximum allowed block count values
        # before detection of the Action Event Word will be discontinued.
        with open(json_file, "r", encoding="utf-8") as file:

            # Read the JSON file into a JSON object
            mabclvs_for_aew_det_json = json.load(file)

        # Fetch the Maximum Allowed Block Limit Count Values for Action
        # Event Word detection from the JSON object
        mabclvs_for_aew_det = mabclvs_for_aew_det_json[action_event]

        # Fetch all directories under the current resource path
        aew_wav_directories = [ p for p in aew_resource_path.iterdir() if p.is_dir() ]

        # Loop through all event action directories
        for directory in aew_wav_directories:

            # Fetch all .WAV files in the next directory
            wav_files = sorted(directory.glob("*.wav"))

            self.aew_audio_config[directory.name] = {}

            # Add each of the .WAV files into the dictionary
            self.aew_audio_config[directory.name]["wav_files"] = np.stack([

                wavfile.read(wav_file)[1].astype(np.float32)

                for wav_file in wav_files
            ])

            # Fetch the length of the first aew audio reference array
            # for this Action Event Word
            first_aew_audio_array = self.aew_audio_config[directory.name]["wav_files"][0]

            self.aew_audio_length = len(first_aew_audio_array)

            # Compute the minimum number of whole live call audio blocks to hold the
            # aew audio reference
            block_size_rem = ((self.aew_audio_length * self.DOWN_SAMPLING_RATE) %
                               self.LIVE_CALL_BLOCK_SIZE)

            duration_in_blocks = int((self.aew_audio_length * self.DOWN_SAMPLING_RATE) /
                              self.LIVE_CALL_BLOCK_SIZE)

            if block_size_rem > 0:

                 duration_in_blocks += 1

            else:

                pass

            # Set the aew duration to the smallest integer multiple of
            # live call blocks
            self.aew_audio_config[directory.name]["duration_in_blocks"] = duration_in_blocks

            # Set the maximum allowed limit block count values for aew detection
            self.aew_audio_config[directory.name]["mabclv_for_aew_det"] = mabclvs_for_aew_det[directory.name]

        # Create dictionary of Action Event Words as keys and having values
        # corresponding to the order in which they will appear in the live
        # call audio
        self.aew_sorted = {
            key: index
            for index, key in enumerate(
                sorted(self.aew_audio_config, key=lambda k: self.aew_audio_config[k]["final_exp_block_count"])
            )
        }

        # Create local variable to hold the index of the first Action Event
        # Word
        self.aew_sorted_curr_idx = min(self.aew_sorted.values())

        self.aew_sorted_final_idx = max(self.aew_sorted.values())

        # for outer_key, inner_dict in self.aew_audio_config.items():
        #
        #     print(outer_key)
        #
        #     for middle_key, middle_value in inner_dict.items():
        #
        #         if type(middle_value) == np.ndarray:
        #
        #             print(f"    {middle_value.shape};")
        #
        #         else:
        #
        #             print(f"    {middle_value}")

        # Generate FIR filter coefficients
        self.FIR_COEFFS = firwin(
            self.NUM_OF_FILTER_TAPS,
            self.CUTOFF_FREQ,
            fs=self.LIVE_CALL_SAMPLE_RATE
        ).astype(np.float32)

        return

    def attempt_aew_detection(self):

        # Keep looping until the indata buffer is ready
        while self.indata_buffer_is_not_ready:

            # Set the flag to indicate the indata buffer state
            self.indata_buffer_is_not_ready = self.indata_buffer.size == 0

        # Update the live call block count
        self.live_call_block_count += 1

        # Get the next index into the list of Action Event Word directories
        next_aew_dir_idx = self.aew_sorted[self.aew_sorted_curr_idx]

        # Get the next Action Event Word duration block size
        self.aew_block_size = self.aew_audio_config[next_aew_dir_idx]["duration_in_blocks"]

        self.mabclv_for_aew_det = self.aew_audio_config[next_aew_dir_idx]["mabclv_for_aew_det"]

        # Append next block of live call audio samples to live
        # history buffer
        self.live_history_buffer = np.concatenate(
            (self.live_history_buffer, self.indata_buffer[:, 0]),
                                             dtype=np.float32)

        # Empty the indata buffer ready for the next live call audio block
        self.indata_buffer: npt.NDArray[np.float32] = np.empty((0, 0), dtype=np.float32)

        filter_input: npt.NDArray[np.float32] = np.empty(0, dtype=np.float32)

        # Does the live history buffer contain enough live call
        # blocks to load to start filtering?
        if len(self.live_history_buffer) == (self.aew_block_size + 2) * self.LIVE_CALL_BLOCK_SIZE:

            # Yes, copy the live history buffer for filtering
            filter_input = self.live_history_buffer.copy()

            # Empty the live history buffer ready for the next block
            self.live_history_buffer = np.empty(0, dtype=np.float32)

            # Indicate that the initial load has been completed
            self.initial_blocks_loaded = True

        # No, does the live history buffer contain the next block and the
        # initial load has taken place?
        elif len(self.live_history_buffer) == self.LIVE_CALL_BLOCK_SIZE and \
                 self.initial_blocks_loaded:

            # Prepend the group delay samples to the live history buffer for filtering
            filter_input = self.live_history_buffer.copy()

            # Empty the live history buffer ready for the next block
            self.live_history_buffer = np.empty(0, dtype=np.float32)

            # Indicate that a subsequent load has been completed
            self.subsequent_block_loaded = True

        if self.initial_blocks_loaded or self.subsequent_block_loaded:

            self.live_history_buffer_is_ready = True

        # No, so save the live history buffer to continue building for the
        # initial load
        else:

            pass

        # Is live history buffer ready to be filtered?
        if self.live_history_buffer_is_ready:

            # noinspection PyTypeChecker
            filter_output, filter_state = lfilter(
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

            aew_detection_buffer: npt.NDArray[np.float32] = np.empty(0, dtype=np.float32)

            subsequent_block_not_loaded = not self.subsequent_block_loaded

            # Is this filter output from the initial live call blocks
            if self.initial_blocks_loaded and subsequent_block_not_loaded:

                # Yes, so select only the latest filtered and down-sampled
                # blocks (6 blocks) for aew detection
                aew_detection_buffer = filtered_output_ds[-((self.blocks_per_aew + 1) * self.aew_block_size):]

            # No, so append next subsequent block to aew detection buffer
            elif self.initial_blocks_loaded and self.subsequent_block_loaded:

                # Remove oldest block from aew detection buffer to make room for
                # the next subsequent block
                aew_detection_buffer = aew_detection_buffer[self.aew_block_size:]

                # Append filter output to previous filtered blocks
                aew_detection_buffer = np.concatenate((aew_detection_buffer, filtered_output_ds), dtype=np.float32)

            else:

                pass

            # Loop until live history buffer needs to be refilled
            aew_is_not_detected = not self.aew_is_detected

            while self.live_history_buffer_is_ready and aew_is_not_detected:

                # Get the next detection candidate
                next_det_cand = aew_detection_buffer[:self.aew_audio_length].copy()

                # Loop until through all offset aew audio references
                offset_index = 0
                offset_refs_remaining = True

                while aew_is_not_detected and offset_refs_remaining:

                    # Get the next aew audio reference
                    next_aew_audio_ref = self.aew_audio_refs[offset_index].copy()

                    # Check for successful detection with or without scaling
                    self.aew_is_detected = self.check_for_detection(next_aew_audio_ref, next_det_cand)

                    aew_is_not_detected = not self.aew_is_detected

                    # Has the aew been detected?
                    if aew_is_not_detected:

                        # No, so try the next aew audio reference
                        offset_index += 1

                        # Have all aew audio references been checked?
                        if offset_index > self.NUM_OF_SUBSAMPLE_OFFSETS - 1:

                            # Yes, so exit while-loop
                            offset_refs_remaining = False

                        # No, so loop again
                        else:

                            pass

                    # yes, so exit while-loop:
                    else:

                        pass

                if aew_is_not_detected:

                    aew_detection_buffer = aew_detection_buffer[1:]

                    if len(aew_detection_buffer) < self.aew_audio_length:

                        # Is the live call block count less than the Maximum Allowed
                        # Block Count Limit Value for the current Action Event Word?
                        if self.live_call_block_count < self.mabclv_for_aew_det:

                            # Yes, so indicate that the Live Call History buffer needs
                            # to topped up with another block of live call audio
                            self.live_history_buffer_is_ready = False

                        # No, so fetch the index of the next Action Event Word dictionary
                        elif self.aew_sorted_curr_idx < (self.aew_sorted_final_idx + 1):

                            self.aew_sorted_curr_idx += 1



                        else:

                            pass






                    else:

                        pass

                else:

                    pass

        else:

            pass

        return

    @staticmethod
    def check_for_detection(aew_audio_array, det_cand_array):

        DETECTION_THRESHOLD = np.float32(1e-3)

        # Check if the detection candidate array is all zeros meaning there
        # can never be an AEW in the live call audio
        if np.all(np.abs(det_cand_array < 0.1)):

            aew_is_detected = False

        else:

            # Select indices where both arrays contain only positive values
            pos_mask = (aew_audio_array > 0) & (det_cand_array > 0)
            neg_mask = (aew_audio_array < 0) & (det_cand_array < 0)

            # Compute the amplitude ratios between corresponding positive-valued
            # audio samples in each audio array to determine if the audio arrays
            # are just scaled versions of each other
            pos_amp_ratios = aew_audio_array[pos_mask] / det_cand_array[pos_mask]

            # Compute the difference between consecutive values of the previously
            # computed amplitude ratios to see if all the positive-valued samples
            # are scaled equally
            pos_ratio_diffs = -np.diff(pos_amp_ratios)
            pos_ratio_diffs[pos_ratio_diffs == 0] = 0.0

            # Compute the amplitude ratios between corresponding negative-valued
            # audio samples in each audio array to determine if the audio arrays
            # are just scaled versions of each other
            neg_amp_ratios = aew_audio_array[neg_mask] / det_cand_array[neg_mask]

            # Compute the difference between consecutive values of the previously
            # computed amplitude ratios to see if all samples are scaled equally
            neg_ratio_diffs = -np.diff(neg_amp_ratios)
            neg_ratio_diffs[neg_ratio_diffs == 0] = 0.0

            # Set to TRUE if audio arrays are just scaled versions of each other
            # for their positive-valued samples
            adj_pos_ratios_are_equal = np.all(pos_ratio_diffs < DETECTION_THRESHOLD)

            # Set to TRUE if audio arrays are just scaled versions of each other
            # for their negative-valued samples
            adj_neg_ratios_are_equal = np.all(neg_ratio_diffs < DETECTION_THRESHOLD)

            # Set to TRUE if the first positive-valued audio sample amplitude ratio
            # is equal to the first negative-valued audio sample amplitude ratio
            # meaning both arrays are scaled equally in both positive and negative
            # directions
            opp_ratios_are_equal = np.abs(pos_amp_ratios[0] - neg_amp_ratios[0]) < DETECTION_THRESHOLD

            if (adj_pos_ratios_are_equal and
                adj_neg_ratios_are_equal and
                opp_ratios_are_equal):

                aew_is_detected = True

            else:

                aew_is_detected = False

        return aew_is_detected

    @staticmethod
    def determine_current_dialogue(self):
        """
        This instance method determines which of the two possible live
        call dialogues is currently being heard on the competition line.

        Either;

        1. The free telephone entries still remaining dialogue is present

        or

        2. The maximum number of permitted free telephone entries
         has been reached dialogue.

        :return:
        """

        current_dialogue = ""



        return current_dialogue









