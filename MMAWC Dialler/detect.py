import numpy as np
from get_first import *

def detect(ref, tgt):
    """
    The purpose of this function is detect if the reference
    array 'ref' is present in the target 'tgt' array and
    return a Boolean value of True if it is detected or
    False if it is not detected.

    :param ref:
    :param tgt:
    :return: detected
    """

    # Create threshold for array detection
    THRESHOLD = np.float32(1e-3)

    # Force array 'a' to have the Numpy float32 datatype
    ref = ref.astype(np.float32)

    # Force array 'b' to have the Numpy float32 datatype
    tgt = tgt.astype(np.float32)

    # Create variable to return Boolean indication
    # that the reference array has been detected in
    # the target array
    detected = False

    # Compute difference between array element values
    # in the reference array and the target array
    diff_values = ref - tgt

    # Compute their absolute values
    abs_values = np.abs(diff_values)

    # Are all array element values less than the threshold value?
    if np.all(abs_values < THRESHOLD):

        # Yes, so the reference array is detected in the target array
        detected = True

    # No, so check if the target array is a scaled version of
    # the reference array
    else:

        # So first check if there is at least one non-zero value
        # in the reference array
        found_non_zero, value, index = get_first_non_zero(ref)

        # Is there a non-zero value in the reference array?
        if found_non_zero:

            # Yes, so compute a scaling value between reference
            # and target arrays
            scaling = tgt[index] / value

            # Reverse scaling of target array to match reference array
            rev = tgt / scaling

            # Now, compute the differences between the reference array
            # the reverse-scaled target array

            rev_diffs = ref - rev

            rev_abs = np.abs(rev_diffs)

            # Are all array element values less than the threshold value?
            if np.all(rev_abs < THRESHOLD):

                # Yes, so the reference array is detected in the scaled
                # target array and indicate it with a Boolean True
                detected = True

            # No
            else:

                # So, indicate that the reference array is not detected
                # in the target array
                detected = False

        # No, so all array elements in the reference array zero
        # and at least one array element in the target array is
        # greater than the threshold value. So the reference
        # area is not detected in the target array.
        else:

            # So, indicate that the reference array is not detected
            # in the target array
            detected = False

    return detected















#
#
# def compare_arrays_windows(a, bw) -> np.ndarray:
#
#     a = a.astype(np.float32)
#
#     bw = bw.astype(np.float32)
#
#     a_diff_bw = a - bw
#
#     # Create a tuple of bools indicating rows which are all zeros
#     rows_with_all_zeros = np.all(a_diff_bw == np.float32(0.0), axis=1)
#
#     for i, value in enumerate(rows_with_all_zeros):
#
#         if value:
#
#             pass
#
#         else:
#
#             # No, is the first element of array b non-zero?
#             if a[0] != np.float32(0.0):
#
#                 # Yes, compute multiple
#                 a_bw_multiple = bw[i, 0] / a[0]
#
#                 # Is array 'b' a multiple of array 'bw'?
#                 if np.all(bw[i] == a_bw_multiple * a):
#
#                     # Yes, so indicate it
#                     rows_with_all_zeros[i] = True
#
#                 # No, so arrays are not identical.
#                 else:
#
#                     # No, so indicate it
#                     rows_with_all_zeros[i] = False
#
#             else:
#
#                 # No, so indicate it
#                 rows_with_all_zeros[i] = False
#
#     # Return result of comparison
#     return rows_with_all_zeros
