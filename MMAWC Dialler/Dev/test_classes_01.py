from Dev.classes import *

# ActionEventDetector("start_of_dialogue")

# print()
# ActionEventDetector("number_confirmation")

print()
ActionEventDetector("entry_confirmation")

# print()
# ActionEventDetector("end_of_round_confirmation")
exit()



LIVE_CALL_BLOCK_SIZE = 416 * 6
rng = np.random.default_rng()
live_call_audio = rng.uniform(-1.0, 1.0, size=(LIVE_CALL_BLOCK_SIZE * 100, 2)).astype(np.float32)

live_call_audio_remaining = True
aew_is_not_detected = True
while live_call_audio_remaining and aew_is_not_detected :

    indata = live_call_audio[:LIVE_CALL_BLOCK_SIZE]

    try:

        if please.indata_buffer.size != 0:

            raise ValueError("indata_buffer is not empty")

        else:

            # Copy next block of live call audio samples
            please.indata_buffer = indata.copy()

            # Keep looping while the live_history_buffer has enough live call audio
            # samples left and the Action Event Word has not been detected
            while please.live_history_buffer_is_ready and please.aew_is_not_detected:

                pass

            if please.aew_is_detected:

                aew_is_not_detected = False

            elif len(live_call_audio[:, 0] > 0):

                live_call_audio = live_call_audio[LIVE_CALL_BLOCK_SIZE:]

            else:

                live_call_audio_remaining = False

    except ValueError as e:

        print(f"Error: {e}")
