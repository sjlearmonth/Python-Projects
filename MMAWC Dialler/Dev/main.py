from classes import *
from scipy.io import wavfile

# Read in the .WAV file of live call audio
# Define the full pathname to the .AWV file where the recorded live call
# audio is located

LIVE_CALL_AUDIO_DIR = Path("../Master/resources/full_dialogues/free_entries_remaining/")
# LIVE_CALL_AUDIO_DIR = Path("../Master/resources/full_dialogues/max_entries_reached/")

LIVE_CALL_AUDIO_FILENAME: str = "FREE_ENTRIES_REMAINING_TRIM_ZPAD.wav"
# LIVE_CALL_AUDIO_FILENAME: str = "MAX_ENTRIES_REACHED_TRIM_ZPAD.wav"

LIVE_CALL_AUDIO_FULL_PATH_TO_FILE = LIVE_CALL_AUDIO_DIR / LIVE_CALL_AUDIO_FILENAME

live_sample_rate, live_call_audio = wavfile.read(LIVE_CALL_AUDIO_FULL_PATH_TO_FILE)

live_call_block_size = 2_400

live_call_block_count_max = int(len(live_call_audio) / live_call_block_size)

indata = np.zeros((live_call_block_size, 2), dtype=np.float32)

MMAWC_dialler = CompetitionDialler()

indata_ = np.empty((0, 2), dtype=np.float32)

while MMAWC_dialler.live_call_status is LiveCallState.ACTIVE_CLEAR:

    # Wait for previous execution to finish
    MMAWC_dialler.ready_for_next_block.clear()

    block_start = MMAWC_dialler.blackhole_output_block_count * live_call_block_size

    block_end = block_start + live_call_block_size

    # Simulated audio block
    indata = live_call_audio[block_start : block_end, : ]

    # Load block on main thread
    MMAWC_dialler.live_call_block_buffer = indata.copy()

    # Unblock worker
    MMAWC_dialler.block_buffer_is_full.set()

    # Block until worker completes
    MMAWC_dialler.ready_for_next_block.wait()

# Request worker termination
MMAWC_dialler.worker_thread.join()

print(f"Dialogue Identity: {MMAWC_dialler.dialogue_identity}")
print(f"Detection Status: {MMAWC_dialler.detection_status}")
print(f"Speech Extract: {MMAWC_dialler.speech_extract}")

#
# if 131 < MMAWC_dialler.blackhole_output_block_count < 134:
#
#     indata += (np.random.rand(live_call_block_size, 1) - 0.5) * 0.08
#
#     indata_ = np.concatenate((indata_, indata), axis=0)
#
#     with print_lock:
#
#         if MMAWC_dialler.blackhole_output_block_count == 134:
#             wavfile.write("indata_corrupted.wav", 48_000, indata_)
#
