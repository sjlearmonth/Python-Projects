import timeit
from tools import *
from typing import TypedDict
import numpy.typing as npt

def audio_callback(indata):

    dialogue_idx = 0; phrase_idx = 0

    phrase_not_detected = True

    sufficient_live_buffer = False

    # Get the next dialogue
    dialogue = dialogues[dialogue_idx]

    # Get the live call buffer for this current dialogue
    live_buffer = dialogue["live_buffer"]

    # Get the current reference audio phrase
    ref_phrase = dialogue["action_phrases"][phrase_idx]["ref"]

    # Get the length of the next reference audio phrase to be detected
    phrase_length = len(ref_phrase)

    # Yes, so add the current audio block to the live buffer
    live_buffer = np.concatenate((live_buffer, indata[:, 0].ravel()))

    # compute the length of the live buffer
    live_buffer_length = len(live_buffer)

    # Update original buffer
    dialogues[dialogue_idx]["live_buffer"] = live_buffer

    # Update the block count
    dialogues[dialogue_idx]["block_count"] += 1

    # Are there enough live call audio in the live buffer?
    if live_buffer_length > phrase_length - 1:

        # Yes, indicate it
        sufficient_live_buffer = True

    else:

        pass

    while sufficient_live_buffer and phrase_not_detected:

        # No, so get the next target of live call audio samples
        target = live_buffer[0: phrase_length]

        # See if the reference audio sample is detected in the target
        detected = detect(ref_phrase, target)

        # Is the reference detected
        if detected:

            # Yes, so indicate it
            phrase_not_detected = False

        else:

            # No, so delete the first audio sample frame from the live buffer
            live_buffer = live_buffer[1:]

            # Update original live buffer array
            dialogues[dialogue_idx]["live_buffer"] = live_buffer

            if len(live_buffer) < phrase_length:

                sufficient_live_buffer = False

            else:

                pass

    return

def test_code():

    global dialogues

    for block in range(15):

        block_data_mono = np.random.rand(800) * 1.9 - 0.95
        block_data_mono = np.asarray(block_data_mono, dtype=np.float32)
        block_data_stereo = np.column_stack((block_data_mono, block_data_mono))

        audio_callback(block_data_stereo)

    return

rec_ref_02 = np.random.rand(10400).astype(np.float32)

# Define the class to capture the configuration for a
# competition call phrase to be detected
class ActionPhrase(TypedDict):
    event_action: str
    phrase_detected: bool
    ref: npt.NDArray[np.float32]

# Define the class to hold all the actionable detectable
# phrases in the competition
class CallDialogue(TypedDict):
    action_phrases: list[ActionPhrase]
    live_buffer: npt.NDArray[np.float32]
    block_count: int

# Create the action phrase object for the phrase heard when the caller
# is asked to press 1 to enter the competition
action_phrase_02: ActionPhrase = {
    "ref": rec_ref_02,
    "event_action": "NEXT_ACTION_PHRASE",
    "phrase_detected": False
}

# Create the call dialogue object heard when the caller still
# has free telephone competition entries
free_entries_remaining_dialogue: CallDialogue = {
    "action_phrases": [action_phrase_02],
    "live_buffer": np.array([], dtype=np.float32),
    "block_count": 0
}

# competition_dialogues: list[CallDialogue] = [free_entries_remaining_dialogue]
dialogues: list[CallDialogue] = [free_entries_remaining_dialogue]


n = 1000



elapsed = timeit.timeit(
    lambda: test_code(),
    number=n
)

average = elapsed / n

print(f"{average:.1f} seconds")
print(f"{average * 1e3:.1f} ms")
print(f"{average * 1e6:.1f} us")




# def test_code():
#
#     global live_buffer, ref_phrase
#
#     sufficient_live_buffer = True
#     phrase_not_detected = True
#     dialogue_idx = 0
#
#     while sufficient_live_buffer and phrase_not_detected:
#
#         # No, so get the next target of live call audio samples
#         target = live_buffer[0: phrase_length]
#
#         # See if the reference audio sample is detected in the target
#         detected = detect(ref_phrase, target)
#
#         # Is the reference detected
#         if detected:
#
#             # Yes, so indicate it
#             phrase_not_detected = False
#
#         else:
#
#             # No, so delete the first audio sample frame from the live buffer
#             live_buffer = live_buffer[1:]
#
#             # Update original live buffer array
#             dialogues[dialogue_idx]["live_buffer"] = live_buffer
#
#             if len(live_buffer) < phrase_length:
#
#                 sufficient_live_buffer = False
#
#             else:
#
#                 pass
#
#     return
#
