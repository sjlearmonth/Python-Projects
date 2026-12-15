import numpy as np

def compare_arrays(a, b) -> bool:

    a_diff_b = a - b

    # Are both arrays identical?
    if (np.all(a_diff_b == np.int16(0)) or
       (np.all(a_diff_b == np.float32(0.0)))):

        # Yes, so indicate it
        are_identical = True

    # No, is the first element of array b non-zero?
    elif a[0] > np.int16(0) or a[0] > np.float32(0.0):

        # Yes, compute multiple
        a_b_multiple = b[0] / a[0]

        # Is array a a multiple of array b?
        if np.all(b == a_b_multiple * a):

            # Yes, so indicate it
            are_identical = True

        # No, so arrays are not identical.
        else:

            # No, so indicate it
            are_identical = False

    else:

        # No, so indicate it
        are_identical = False

    # Return result of comparison
    return are_identical



aa = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9])
bb = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9])

aa_bb_identical = compare_arrays(aa, bb)

if aa_bb_identical:

    print("Arrays are identical.")

else:

    print("Arrays are not identical.")
