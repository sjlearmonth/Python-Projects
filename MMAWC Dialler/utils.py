import pyautogui
import time
import subprocess
import re

def get_competition_number():

    number = input("Type the competition entry telephone number: ")

    comp_num_is_valid = False

    while not comp_num_is_valid:

        if re.fullmatch(r"03\d{9}", number):

            comp_num_is_valid = True

        else:

            print("ERROR: You have typed an invalid competition entry telephone number.\nTry again.\n")

            number = input("Type the competition entry telephone number: ")

    return number

def get_number_of_entries():

    entries = input("Type the maximum number of competition entries: ")

    entries_is_valid = False

    while not entries_is_valid:

        try:

            number = int(entries)

            if number > 0:

                entries_is_valid = True

            else:

                print("ERROR: You have typed an invalid maximum number of competition entries.\nTry again.\n")

                entries = input("Type the maximum number of competition entries: ")

        except ValueError:

            print("ERROR: You have typed an invalid maximum number of competition entries.\nTry again.\n")

            entries = input("Type the maximum number of competition entries: ")

    return entries


def dial(number):

    # --------------------------------------------------
    # Phone window position and size
    # --------------------------------------------------

    PHONE_POSITION = (700, 100)
    PHONE_SIZE = (500, 700)

    # --------------------------------------------------
    # Keypad button position
    # --------------------------------------------------

    KEYPAD_BUTTON = (1070, 125)

    # --------------------------------------------------
    # Keypad coordinates positions
    # --------------------------------------------------

    keypad = {
        "1": (980, 291),
        "2": (1073, 291),
        "3": (1166, 291),

        "4": (980, 374),
        "5": (1073, 374),
        "6": (1166, 374),

        "7": (980, 456),
        "8": (1073, 456),
        "9": (1166, 456),

        "*": (980, 539),
        "0": (1073, 539),
        "#": (1166, 539),
    }

    # --------------------------------------------------
    # Green call button
    # --------------------------------------------------

    CALL_BUTTON = (1072, 625)

    # --------------------------------------------------
    # Activate Phone
    # --------------------------------------------------

    # print()
    # print("Opening Phone...")

    subprocess.run([
        "osascript",
        "-e",
        'tell application "Phone" to activate'
    ])

    time.sleep(1)

    # --------------------------------------------------
    # Position and resize Phone window
    # --------------------------------------------------

    # print("Positioning Phone window...")

    apple_script = f'''
    tell application "System Events"
        tell process "Phone"
            set position of window 1 to {{{PHONE_POSITION[0]}, {PHONE_POSITION[1]}}}
            set size of window 1 to {{{PHONE_SIZE[0]}, {PHONE_SIZE[1]}}}
        end tell
    end tell
    '''

    subprocess.run([
        "osascript",
        "-e",
        apple_script
    ])

    time.sleep(1)

    # --------------------------------------------------
    # Open keypad
    # --------------------------------------------------

    pyautogui.click(KEYPAD_BUTTON, duration=0.4)
    time.sleep(1)

    # --------------------------------------------------
    # Enter number
    # --------------------------------------------------

    # print(f"Dialling {number}...")

    for digit in number:

        x, y = keypad[digit]

        pyautogui.click(x, y)

        time.sleep(0.05)

    time.sleep(1)

    # print()
    # print(f"Number entered: {number}")
    # print()

    # --------------------------------------------------
    # Make call
    # --------------------------------------------------

    # print("Calling...")

    pyautogui.click(*CALL_BUTTON)

    # print("Call button clicked.")

    time.sleep(2)

    # --------------------------------------------------
    # Open in-call keypad
    # --------------------------------------------------

    # print("Opening in-call keypad...")

    IN_CALL_KEYPAD_BUTTON = (980, 130)

    # print(f"Moving mouse to {IN_CALL_KEYPAD_BUTTON}...")

    pyautogui.moveTo(
        *IN_CALL_KEYPAD_BUTTON,
        duration=0.5
    )

    time.sleep(1)

    pyautogui.click()

    # print("Clicked in-call keypad button.")

    # --------------------------------------------------
    # Click 1 on the in-call keypad
    # --------------------------------------------------

    IN_CALL_KEYPAD_BUTTON_1 = (1136, 183)

    # print(f"Moving mouse to {IN_CALL_KEYPAD_BUTTON_1}...")

    pyautogui.moveTo(
        *IN_CALL_KEYPAD_BUTTON_1,
        duration=0.1
    )

    time.sleep(46)

    pyautogui.click()

    # --------------------------------------------------
    # Click red end call button on the in-call keypad
    # --------------------------------------------------

    time.sleep(5)

    IN_CALL_END_CALL_BUTTON = (1262, 87)

    # print(f"Moving mouse to {IN_CALL_END_CALL_BUTTON}...")

    pyautogui.moveTo(
        *IN_CALL_END_CALL_BUTTON,
        duration=0.5
    )

    time.sleep(1)

    pyautogui.click()
