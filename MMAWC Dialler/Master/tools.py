import numpy as np
import sounddevice as sd
import time

def find_blackhole_device():

    devices = sd.query_devices()

    for device_number, device in enumerate(devices):

        if "BlackHole 2ch" in device["name"]:

            return device_number

    raise RuntimeError("BlackHole 2ch audio device not found")

def get_first_non_zero(input_array):
    """
    This function checks the parameter 'input_array'
    for the first array element having a non-zero
    value.

    It returns a Boolean value of True if an array
    element has been found with a non-zero value
    before all elements in the array have been checked.
    It also returns the element value and its index in the array.

    If all elements have been checked and there are no
    elements with a non-zero value in the array, that is,
    all elements in the array have a value of zero, then
    a Boolean value of False is returned and two values
    of None are returned to indicate that there are no
    element values or index to return

    :param input_array:
    :return: all_elements_not_checked, value, index
    """

    # Initialize variables to store the array element value
    # and its index into the array
    value = 0.0; index = 0

    # Get the length of the array
    array_length = len(input_array)

    # Indicate that no non-zero value has been found yet
    non_zero_not_found = True

    # Indicate that not all array elements have been checked
    all_elements_not_checked = True

    # Loop until either a non-zero value has been found or
    # all array elements have been checked
    while non_zero_not_found and all_elements_not_checked:

        # Get the next array element value
        value = input_array[index]

        # Is this array element value greater than 0.0?
        if value > 0.0:

            # Yes, so indicate it with a Boolean
            non_zero_not_found = False

        # No
        else:

            # Are there any other array elements to check?
            if index < array_length:

                # Yes, so advance to next index
                index += 1

            # No, all array elements have been checked
            else:

                # Yes, indicate it with a Boolean value
                all_elements_not_checked = False

                # Set element array value to None
                value = None

                # Set element array index to None
                index = None

    return all_elements_not_checked, value, index

def detect(ref, tgt):
    """
    The purpose of this function is detect if the reference
    array 'ref' is present in the target 'tgt' array and
    return a Boolean value of True if it is detected or
    False if it is not detected.

    Both 'ref' and 'tgt' are both Numpy 1D arrays of equal length.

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
    # that the reference array has been detected or not in
    # the target array
    detected = False

    # Compute difference between array element values
    # in the reference array and the target array

    # skip_step = int(len(ref) / 250)
    # ref = ref[::skip_step]
    # tgt = tgt[::skip_step]

    diff_values = ref - tgt

    # Compute their absolute values
    abs_values = np.abs(diff_values)

    # Are all array element values less than the threshold value?
    if np.all(abs_values < THRESHOLD):

        # Yes, so the reference array is detected in the target array
        detected = True

    else:

        # No, so indicate that the reference array is not detected
        # in the target array
        detected = False

    return detected
