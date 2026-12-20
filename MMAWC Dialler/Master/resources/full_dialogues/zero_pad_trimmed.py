from turtledemo.chaos import line

import numpy as np
from scipy.io.wavfile import read, write
from pathlib import Path

##############################################################
# This programs reads a stereo audio .WAV file and prepends it
# with a number of rows of zeros to replicate the live call
# audio on the competition line heard before the call connects
# after dialling the competition line.
#
# The prepended stereo audio is then saved as a new .WAV file
##############################################################

ZPAD_DURATION_SECS = 6.0

LIVE_CALL_SAMPLING_RATE = 48_000

NUMBER_OF_ZPAD_ROWS = int(ZPAD_DURATION_SECS * LIVE_CALL_SAMPLING_RATE)

##############################################################
# Free Entries Remaining
##############################################################

FER_LIVE_CALL_AUDIO_DIR = Path("free_entries_remaining/")

FER_LIVE_CALL_AUDIO_FILENAME_TRIM: str = "FREE_ENTRIES_REMAINING_TRIM.wav"

FER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM = FER_LIVE_CALL_AUDIO_DIR / FER_LIVE_CALL_AUDIO_FILENAME_TRIM

FER_LIVE_CALL_AUDIO_FILENAME_TRIM_ZPAD: str = "FREE_ENTRIES_REMAINING_TRIM_ZPAD.wav"

FER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM_ZPAD = FER_LIVE_CALL_AUDIO_DIR / FER_LIVE_CALL_AUDIO_FILENAME_TRIM_ZPAD

fer_live_sample_rate, fer_live_call_audio_trim = read(FER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM)

fer_live_call_audio_trim_zpad = np.pad(fer_live_call_audio_trim, ((NUMBER_OF_ZPAD_ROWS, 0), (0, 0)), mode="constant")

write(FER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM_ZPAD, LIVE_CALL_SAMPLING_RATE, fer_live_call_audio_trim_zpad)

##############################################################
# Max Entries Reached
##############################################################

MER_LIVE_CALL_AUDIO_DIR = Path("max_entries_reached/")

MER_LIVE_CALL_AUDIO_FILENAME_TRIM: str = "MAX_ENTRIES_REACHED_TRIM.wav"

MER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM = MER_LIVE_CALL_AUDIO_DIR / MER_LIVE_CALL_AUDIO_FILENAME_TRIM

MER_LIVE_CALL_AUDIO_FILENAME_TRIM_ZPAD: str = "MAX_ENTRIES_REACHED_TRIM_ZPAD.wav"

MER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM_ZPAD = MER_LIVE_CALL_AUDIO_DIR / MER_LIVE_CALL_AUDIO_FILENAME_TRIM_ZPAD

mer_live_sample_rate, mer_live_call_audio_trim = read(MER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM)

mer_live_call_audio_trim_zpad = np.pad(mer_live_call_audio_trim, ((NUMBER_OF_ZPAD_ROWS, 0), (0, 0)), mode="constant")

write(MER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM_ZPAD, LIVE_CALL_SAMPLING_RATE, mer_live_call_audio_trim_zpad)
