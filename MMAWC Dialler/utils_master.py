import pyautogui
import time
import subprocess
import re
import os

# ==========================================================
# GET COMPETITION TELEPHONE NUMBER
# ==========================================================

def get_competition_number():

    number = input(
        "Type the competition entry telephone number: "
    )

    while True:

        if re.fullmatch(r"03\d{9}", number):
            return number

        print()
        print(
            "ERROR: You have typed an invalid competition "
            "entry telephone number."
        )
        print("Try again.")
        print()

        number = input(
            "Type the competition entry telephone number: "
        )


# ==========================================================
# WAIT FOR CALL TO CONNECT
# ==========================================================

def wait_for_call_connected():

    # ------------------------------------------------------
    # Locate the 0:00 template relative to this file.
    #
    # This means it still works if PyCharm's working
    # directory changes.
    # ------------------------------------------------------

    script_dir = os.path.dirname(
        os.path.abspath(__file__)
    )

    template_file = os.path.join(
        script_dir,
        "call_start_time_at_000.png"
    )

    print()
    print("Waiting for call to connect...")

    while True:

        try:

            match = pyautogui.locateOnScreen(
                template_file,
                confidence=0.95
            )

            if match is not None:

                connected_time = time.perf_counter()

                centre = pyautogui.center(match)

                print()
                print("Call connected at 0:00")
                print(
                    f"Timer detected at: "
                    f"x={centre.x}, y={centre.y}"
                )
                print()

                return connected_time

        except pyautogui.ImageNotFoundException:

            pass

        time.sleep(0.01)


def call_is_still_active():

    try:

        match = pyautogui.locateOnScreen(
            "call_start_time_at_000.png",
            confidence=0.70
        )

        return match is not None

    except pyautogui.ImageNotFoundException:

        return False


# ==========================================================
# DIAL TELEPHONE NUMBER
# ==========================================================

def dial(
    number,
    maximum_event,
    listen_for_maximum
):

    # ======================================================
    # PHONE WINDOW
    # ======================================================

    PHONE_POSITION = (700, 100)

    PHONE_SIZE = (500, 700)


    # ======================================================
    # NORMAL PHONE KEYPAD BUTTON
    # ======================================================

    KEYPAD_BUTTON = (1070, 125)


    # ======================================================
    # NORMAL PHONE KEYPAD
    # ======================================================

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


    # ======================================================
    # NORMAL CALL BUTTON
    # ======================================================

    CALL_BUTTON = (1072, 625)


    # ======================================================
    # IN-CALL CONTROLS
    # ======================================================

    # Button which opens the in-call keypad

    IN_CALL_KEYPAD_BUTTON = (980, 130)

    # Number 1 on the in-call keypad

    IN_CALL_KEYPAD_BUTTON_1 = (1136, 183)

    # Red end-call button

    IN_CALL_END_CALL_BUTTON = (1262, 87)


    # ======================================================
    # MAKE SURE SPEECH DETECTION IS DISABLED BEFORE CALL
    # ======================================================

    listen_for_maximum.clear()


    # ======================================================
    # ACTIVATE PHONE APP
    # ======================================================

    # ======================================================
    # ACTIVATE PHONE APP
    # ======================================================

    print("Opening Phone app...")

    subprocess.run([
        "osascript",
        "-e",
        'tell application "Phone" to activate'
    ])

    time.sleep(1.5)

    # ======================================================
    # POSITION AND RESIZE PHONE WINDOW
    # ======================================================

    apple_script = f'''
    tell application "System Events"

        tell process "Phone"

            set frontmost to true

            delay 0.5

            set position of window 1 to {{{PHONE_POSITION[0]}, {PHONE_POSITION[1]}}}

            delay 0.5

            set size of window 1 to {{{PHONE_SIZE[0]}, {PHONE_SIZE[1]}}}

            delay 0.5

            set actualPosition to position of window 1
            set actualSize to size of window 1

            return "Position: " & actualPosition & " Size: " & actualSize

        end tell

    end tell
    '''

    result = subprocess.run(
        ["osascript", "-e", apple_script],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:

        print(
            "Phone window:",
            result.stdout.strip()
        )

    else:

        print("ERROR resizing Phone window:")
        print(result.stderr)

    time.sleep(1)


    # ======================================================
    # POSITION PHONE WINDOW
    # ======================================================

    apple_script = f'''
    tell application "System Events"

        tell process "Phone"

            set position of window 1 to {{
                {PHONE_POSITION[0]},
                {PHONE_POSITION[1]}
            }}

            set size of window 1 to {{
                {PHONE_SIZE[0]},
                {PHONE_SIZE[1]}
            }}

        end tell

    end tell
    '''

    # ======================================================
    # PHONE WINDOW
    # ======================================================

    PHONE_POSITION = (700, 100)
    PHONE_SIZE = (500, 700)

    # ======================================================
    # OPEN PHONE APP
    # ======================================================

    print("Opening Phone app...")

    subprocess.run([
        "osascript",
        "-e",
        'tell application "Phone" to activate'
    ])

    time.sleep(1)

    # ======================================================
    # POSITION AND RESIZE PHONE WINDOW
    # ======================================================

    apple_script = f'''
    tell application "System Events"
        tell process "Phone"
            set frontmost to true
            set position of window 1 to {{{PHONE_POSITION[0]}, {PHONE_POSITION[1]}}}
            set size of window 1 to {{{PHONE_SIZE[0]}, {PHONE_SIZE[1]}}}
        end tell
    end tell
    '''

    result = subprocess.run(
        ["osascript", "-e", apple_script],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("Phone positioning error:")
        print(result.stderr)

    time.sleep(0.5)

    # ======================================================
    # READ BACK ACTUAL WINDOW SIZE
    # ======================================================

    apple_script = '''
    tell application "System Events"
        tell process "Phone"
            set {xPos, yPos} to position of window 1
            set {winWidth, winHeight} to size of window 1
            return (xPos as text) & "," & (yPos as text) & "," & ¬
                   (winWidth as text) & "," & (winHeight as text)
        end tell
    end tell
    '''

    result = subprocess.run(
        ["osascript", "-e", apple_script],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        values = result.stdout.strip().split(",")

        if len(values) == 4:
            print(
                f"Phone window: "
                f"Position=({values[0]}, {values[1]}) "
                f"Size=({values[2]}, {values[3]})"
            )
    else:
        print("Unable to read Phone window size:")

    print(result.stderr)

    time.sleep(1)

    # ======================================================
    # OPEN PHONE KEYPAD
    # ======================================================

    print("Opening keypad...")

    pyautogui.click(
        KEYPAD_BUTTON,
        duration=0.4
    )

    time.sleep(1)


    # ======================================================
    # ENTER TELEPHONE NUMBER
    # ======================================================

    print(
        f"Entering telephone number: {number}"
    )

    for digit in number:

        x, y = keypad[digit]

        pyautogui.click(
            x,
            y
        )

        time.sleep(0.05)


    # ======================================================
    # START CALL
    # ======================================================

    time.sleep(1)

    print("Starting call...")

    pyautogui.click(
        *CALL_BUTTON
    )


    # ======================================================
    # WAIT FOR ACTUAL CONNECTION AT 0:00
    # ======================================================

    connected_time = wait_for_call_connected()


    # ======================================================
    # START LISTENING FOR "MAXIMUM"
    #
    # Recognition begins at the actual 0:00 point.
    # ======================================================

    listen_for_maximum.set()

    print("-----------------------------------------")
    print('0:00 - listening for "maximum"')
    print("-----------------------------------------")


    # ======================================================
    # OPEN IN-CALL KEYPAD
    # ======================================================

    # Give the connected-call popup a moment to settle.

    time.sleep(0.5)

    pyautogui.moveTo(
        *IN_CALL_KEYPAD_BUTTON,
        duration=0.2
    )

    pyautogui.click()

    print("In-call keypad opened")


    # ======================================================
    # 0 - 20 SECONDS
    #
    # ONLY during this period do we care about "maximum".
    # ======================================================

    while True:

        elapsed = (
            time.perf_counter()
            - connected_time
        )

        # --------------------------------------------------
        # MAXIMUM DETECTED
        # --------------------------------------------------

        if maximum_event.is_set():

            listen_for_maximum.clear()

            print()
            print("-----------------------------------------")
            print(
                f'"maximum" detected at '
                f'{elapsed:.2f} seconds'
            )
            print("Ending call immediately")
            print("-----------------------------------------")
            print()

            pyautogui.click(
                *IN_CALL_END_CALL_BUTTON
            )

            return "maximum"


        # --------------------------------------------------
        # 20 SECOND LIMIT REACHED
        # --------------------------------------------------

        if elapsed >= 20.0:
            break

        time.sleep(0.01)


    # ======================================================
    # 20 SECONDS
    #
    # STOP LISTENING FOR "MAXIMUM"
    # ======================================================

    listen_for_maximum.clear()

    print()
    print("-----------------------------------------")
    print("20 seconds reached")
    print('"maximum" was not detected')
    print("Speech detection disabled for this call")
    print("-----------------------------------------")
    print()


    # ======================================================
    # WAIT UNTIL 46 SECONDS
    # ======================================================

    while True:

        elapsed = (
            time.perf_counter()
            - connected_time
        )

        if elapsed >= 46.0:
            break

        time.sleep(0.01)


    # ======================================================
    # PRESS 1 AT 46 SECONDS
    # ======================================================

    print("-----------------------------------------")
    print("46 seconds reached - pressing 1")
    print("-----------------------------------------")

    pyautogui.moveTo(
        *IN_CALL_KEYPAD_BUTTON_1,
        duration=0.1
    )

    pyautogui.click()


    # ======================================================
    # WAIT UNTIL 58 SECONDS
    # ======================================================

    while True:

        elapsed = (
            time.perf_counter()
            - connected_time
        )

        if elapsed >= 58.0:
            break

        time.sleep(0.01)


    # ======================================================
    # END CALL AT 58 SECONDS
    # ======================================================

    print()
    print("-----------------------------------------")
    print("58 seconds reached - ending call")
    print("-----------------------------------------")
    print()

    pyautogui.moveTo(
        *IN_CALL_END_CALL_BUTTON,
        duration=0.2
    )

    pyautogui.click()


    # ======================================================
    # RETURN TO dial-master.py
    # ======================================================

    return "58_seconds"
