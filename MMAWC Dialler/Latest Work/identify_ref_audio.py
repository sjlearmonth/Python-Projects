import numpy as np
from scipy.io import wavfile
from numpy.lib.stride_tricks import sliding_window_view

def compare_arrays(a, bw) -> np.ndarray:

    a = a.astype(np.float32)

    bw = bw.astype(np.float32)

    a_diff_bw = a - bw

    # Create a tuple of bools indicating rows which are all zeros
    rows_with_all_zeros = np.all(a_diff_bw == np.float32(0.0), axis=1)

    for i, value in enumerate(rows_with_all_zeros):

        if value:

            pass

        else:

            # No, is the first element of array b non-zero?
            if a[0] != np.float32(0.0):

                # Yes, compute multiple
                a_bw_multiple = bw[i, 0] / a[0]

                # Is array 'b' a multiple of array 'bw'?
                if np.all(bw[i] == a_bw_multiple * a):

                    # Yes, so indicate it
                    rows_with_all_zeros[i] = True

                # No, so arrays are not identical.
                else:

                    # No, so indicate it
                    rows_with_all_zeros[i] = False

            else:

                # No, so indicate it
                rows_with_all_zeros[i] = False

    # Return result of comparison
    return rows_with_all_zeros

def xc(a, b) -> np.ndarray:
    """
    Compute the cross-correlation of the
    Numpy 1D arrays a and b and normalize
    the result to the norm of a.

    The length of b should be equal to or
    greater than the length of a.

    :param a:
    :param b:
    :return: a_xc_b
    """

    # Force array 'a' to have a type of Numpy float32
    a = a.astype(np.float32)

    # Force array 'b' to have a type of Numpy float32
    b = b.astype(np.float32)

    # Compute length of sliding array, a
    len_a = len(a)

    # Compute length of static array, b
    len_b = len(b)

    # Compute the length of the final cross-correlation result
    len_xc = len_b - len_a + 1

    # Create a Numpy 1D array of zeros for the cross-correlation result
    a_xc_b = np.zeros(len_xc)

    b_windows = sliding_window_view(b, len(a))

    a_bw_diff = a - b_windows

    a_bw_d_abs = np.abs(a_bw_diff)

    a_bw_d_a_sum = np.sum(a_bw_d_abs, axis=-1)

    a_bw_d_a_s_max = np.max(a_bw_d_a_sum)

    # Compute the difference between a and the next segment of b
    a_bw_are_identical = compare_arrays(a, b_windows)

    for index, value in enumerate(a_bw_are_identical):

        if value:

            a_xc_b_result = 0.0

        else:

            max_a_seg_diffs_area = a_bw_d_a_s_max * len_xc

            xc_rating = a_bw_d_a_sum[index] / max_a_seg_diffs_area

            a_xc_b_result = xc_rating

        a_xc_b[index] = np.float32(1.0) - a_xc_b_result

    return a_xc_b

# a = np.random.rand(42720).astype(np.float32)
# b = np.random.rand(3120000).astype(np.float32)
# start = int(len(b) / 4) - 1
# end = start + len(a)
#
# b[ start : end ] = a
#
# act_c = xc(a, b)
# act_c_max_idx = np.argmax(act_c)
# plt.plot(act_c)
# plt.show()
# exit()

# SAMPLE_RATE = 48000

#################################
# Load the reference audio file
#################################
# REF_AUDIO_FILENAME = "please_press_1__38_01_to_38.90.wav"
# # REF_AUDIO_FILENAME = "thanks__ENTRY_CONFIRMED.wav"
# ref_sample_rate, ref_audio = wavfile.read(REF_AUDIO_FILENAME)
#
# # Make absolutely sure the reference audio data is an ndarray
# ref_audio = np.asarray(ref_audio, dtype=np.float32)
#
# print(f"len(ref_audio): {len(ref_audio)}")

#################################
# Load the live audio file
#################################
LIVE_AUDIO_FILENAME = "COMPLETE_FREE_PHONE_CALL_ENTRY_RECORDING.wav"

live_sample_rate, live_audio = wavfile.read(LIVE_AUDIO_FILENAME)

# Make absolutely sure the live audio data is an ndarray
live_audio = np.asarray(live_audio, dtype=np.float32)
print(f"len(live_audio): {len(live_audio)}")

SAMPLE_BLOCK = 4800

start_sample = int(36.0 * live_sample_rate)
end_sample = int(40.0 * live_sample_rate)

live_audio_sample = live_audio[start_sample:end_sample]
print(f"len(live_audio_sample): {len(live_audio_sample)}")

# Select portion and save as WAV file
start_sample = int(38.0 * live_sample_rate)
end_sample = int(39.595 * live_sample_rate)

selected_audio = live_audio[start_sample:end_sample]

wavfile.write(
    "please_press_1_on_your_key_pad.wav",
    live_sample_rate,
    selected_audio
)
# Select portion and save as WAV file

# audio_live_xc = xc(ref_audio, live_audio_sample)
# plt.plot(audio_live_xc)
# plt.show()

# ref_audio_padded = np.zeros(len(ref_audio) * 2)
# print(f"length: {len(ref_audio)/4:.2f}");exit()
# start = len(ref_audio_padded) / 4
# start = int(start)
#
# end = 3 * len(ref_audio_padded) / 4
# end = int(end)

# ref_audio_padded[ start : end ] = ref_audio


# XC_BUFFER_LENGTH = live_audio_length
#
# buffer = np.zeros(XC_BUFFER_LENGTH)
#
# def compute_xc(ref_block, live_block):
#
#     global buffer
#
#     ref = ref_block.astype(np.float32)
#
#     live = live_block.astype(np.float32)
#
#     if buffer is None:
#
#         buffer = live
#
#     else:
#
#         buffer = np.concatenate(buffer, live)
#
#     # xc_result = xc()
#
#     return


# a = np.random.rand(100).astype(np.float32)
# b = np.random.rand(1000).astype(np.float32)
# b[450 : 550] = a * np.int16(1.8)
#
# act_c = xc(a, b)
# act_c_max_idx = np.argmax(act_c)
# plt.plot(act_c)
# plt.show()

# def compare_arrays(a, b) -> bool:
#
#     a_diff_b = a - b
#
#     # Are both arrays identical?
#     if np.all(a_diff_b == np.float32(0.0)):
#
#         # Yes, so indicate it
#         are_identical = True
#
#     # No, is the first element of array b non-zero?
#     elif a[0] != np.float32(0.0):
#
#         # Yes, compute multiple
#         a_b_multiple = b[0] / a[0]
#
#         # Is array a a multiple of array b?
#         if np.all(b == a_b_multiple * a):
#
#             # Yes, so indicate it
#             are_identical = True
#
#         # No, so arrays are not identical.
#         else:
#
#             # No, so indicate it
#             are_identical = False
#
#     else:
#
#         # No, so indicate it
#         are_identical = False
#
#     # Return result of comparison
#     return are_identical

# Select portion and save as WAV file
# start_sample = int(38.0 * live_sample_rate)
# end_sample = int(39.595 * live_sample_rate)
#
# selected_audio = live_audio[start_sample:end_sample]
#
# wavfile.write(
#     "please_press_1_on_your_key_pad.wav",
#     live_sample_rate,
#     selected_audio
# )
# Select portion and save as WAV file
# start_sample = int(47.92 * live_sample_rate)
# end_sample = int(48.33 * live_sample_rate)
#
# selected_audio = live_audio[start_sample:end_sample]
#
# wavfile.write(
#     "you_have_been__47_92_to_48_33.wav",
#     live_sample_rate,
#     selected_audio
# )
