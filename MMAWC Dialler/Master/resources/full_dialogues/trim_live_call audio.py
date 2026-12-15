import numpy as np
from scipy.io.wavfile import read, write
from pathlib import Path

##############################################################
# Free Entries Remaining
##############################################################

FER_LIVE_CALL_AUDIO_DIR_ORIG = Path("free_entries_remaining/")

FER_LIVE_CALL_AUDIO_FILENAME_ORIG: str = "FREE_ENTRIES_REMAINING_ORIG.wav"

FER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_ORIG = FER_LIVE_CALL_AUDIO_DIR_ORIG / FER_LIVE_CALL_AUDIO_FILENAME_ORIG

FER_LIVE_CALL_AUDIO_FILENAME_TRIM: str = "FREE_ENTRIES_REMAINING_TRIM.wav"

FER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM = FER_LIVE_CALL_AUDIO_DIR_ORIG / FER_LIVE_CALL_AUDIO_FILENAME_TRIM

FER_MIN_THRESHOLD_TRIM = np.float32(0.000025)

fer_live_sample_rate, fer_live_call_audio = read(FER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_ORIG)

fer_indices = np.flatnonzero(fer_live_call_audio[:, 0] > FER_MIN_THRESHOLD_TRIM)

fer_live_call_audio_trimmed = fer_live_call_audio[fer_indices[0] + 1:, :] if fer_indices.size else fer_live_call_audio[:0, :]

write(FER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM, 48_000, fer_live_call_audio_trimmed)

##############################################################
# Maximum Entries Reached
##############################################################

MER_LIVE_CALL_AUDIO_DIR_ORIG = Path("max_entries_reached/")

MER_LIVE_CALL_AUDIO_FILENAME_ORIG: str = "MAX_ENTRIES_REACHED_ORIG.wav"

MER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_ORIG = MER_LIVE_CALL_AUDIO_DIR_ORIG / MER_LIVE_CALL_AUDIO_FILENAME_ORIG

MER_LIVE_CALL_AUDIO_FILENAME_TRIM: str = "MAX_ENTRIES_REACHED_TRIM.wav"

MER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM = MER_LIVE_CALL_AUDIO_DIR_ORIG / MER_LIVE_CALL_AUDIO_FILENAME_TRIM

mer_live_sample_rate, mer_live_call_audio = read(MER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_ORIG)

MER_MIN_THRESHOLD_TRIM = np.float32(0.000025)

mer_indices = np.flatnonzero(np.abs(mer_live_call_audio[:, 0]) > MER_MIN_THRESHOLD_TRIM)

mer_live_call_audio_trimmed = mer_live_call_audio[mer_indices[0] + 1:, :] if mer_indices.size else mer_live_call_audio[:0, :]

write(MER_LIVE_CALL_AUDIO_FULL_PATH_TO_FILE_TRIM, 48_000, mer_live_call_audio_trimmed)


