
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
            if index < array_length - 1:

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












# import numpy as np

# test_array = np.array([0, 1, 0, 4, 5, 6, 7, 8, 9])
# # test_array = np.zeros(9, dtype=int).ravel()
# # test_array[-1] = 8
#
#
# all_checked, val, idx = get_first_non_zero(test_array)
#
# print()
# if not all_checked:
#
#     print("All elements checked and all elements have a value of zero")
#     print(f"Array value: {val}")
#     print(f"Array index: {idx}")
#
# else:
#
#     print(f"A non-zero value has been found in the array {test_array}")
#     print(f"test_array[{idx}] = {test_array[idx]}")
#
