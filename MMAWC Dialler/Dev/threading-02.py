import threading
import numpy as np
from pathlib import Path
from scipy.io import wavfile

def worker():

    live_call_in_progress = True

    live_call_history_buffer = np.empty((0, 2), dtype=np.float32)

    while live_call_in_progress:

        # Block until main thread provides new data
        buffer_is_full.wait()

        # Reset event for next execution
        buffer_is_full.clear()

        # Check whether worker should terminate
        if end_of_call.is_set():

            live_call_in_progress = False

            wavfile.write("live_call_history_buffer.wav", 48_000, live_call_history_buffer)

        else:

            # Read shared argument
            block = indata.copy()

            # Process data
            live_call_history_buffer = np.append(live_call_history_buffer, block, axis=0)


            # Signal completion
            ready_for_next_block.set()

    return

# Create synchronization events
buffer_is_full = threading.Event()
ready_for_next_block = threading.Event()
end_of_call = threading.Event()

LIVE_CALL_AUDIO_DIR = Path("../Master/resources/full_dialogues/free_entries_remaining/")

LIVE_CALL_AUDIO_FILENAME: str = "FREE_ENTRIES_REMAINING_TRIM.wav"

LIVE_CALL_AUDIO_FULL_PATH_TO_FILE = LIVE_CALL_AUDIO_DIR / LIVE_CALL_AUDIO_FILENAME

live_sample_rate, live_call_audio = wavfile.read(LIVE_CALL_AUDIO_FULL_PATH_TO_FILE)

live_call_block_size = 2_400

live_call_block_count = 0

live_call_block_count_max = int(len(live_call_audio) / live_call_block_size)

live_call_audio_is_available = live_call_block_count < (live_call_block_count_max + 1)

indata = np.zeros((live_call_block_size, 2), dtype=np.float32)

# MAIN THREAD

worker_thread = threading.Thread(target=worker)

worker_thread.start()

while live_call_block_count < 100:

    # Wait for previous execution to finish
    ready_for_next_block.clear()

    block_start = live_call_block_count * live_call_block_size

    block_end = block_start + live_call_block_size

    # Simulated audio block
    indata[:live_call_block_size, :] = live_call_audio[block_start : block_end, : ]

    # Unblock worker
    buffer_is_full.set()

    # Block until worker completes
    ready_for_next_block.wait()

    live_call_block_count += 1

# Request worker termination
end_of_call.set()
buffer_is_full.set()

worker_thread.join()

print("Main thread finished.")
