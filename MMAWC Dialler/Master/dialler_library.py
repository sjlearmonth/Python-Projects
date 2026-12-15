import pyautogui, subprocess
import time, re
from tools import *

BLACKHOLE_DEVICE = find_blackhole_device()
RECORDING_RATE = np.int16(8000)
SAMPLE_RATE = RECORDING_RATE
BLOCK_PERIOD = np.float32(0.1)
BLOCK_SIZE = np.int16(RECORDING_RATE * BLOCK_PERIOD )

# ==========================================================
# GET COMPETITION TELEPHONE NUMBER
# ==========================================================

def get_competition_entry_number():

    number = input("Type the competition entry telephone number: ")

    number_valid_not_entered_yet = True

    while number_valid_not_entered_yet:

        if re.fullmatch(r" *0 *3(?: *\d){9} *", number):

            number_valid_not_entered_yet = False

        else:

            print("ERROR: You have typed an invalid competition entry telephone number.\nTry again.\n")

            number = input("Type the competition entry telephone number: ")

    number = number.replace(" ", "")

    MAGENTA = "\033[35m"
    RESET = "\033[0m"

    number_formatted = f"{number[:4]} {number[4:7]} {number[7:]}"

    print()
    print(f"Thank you. You have entered the valid free entry number: {MAGENTA}{number_formatted}{RESET}")
    print()

    return number

# ==========================================================
# GET SIM LINE
# ==========================================================

def get_sim_line():

    MAGENTA = "\033[35m"
    RESET = "\033[0m"

    sim_line = input("Select SIM Line - Personal(p) or MMAWC-01(m): ")

    sim_line_str = None

    sim_line_not_entered_yet = True

    while sim_line_not_entered_yet:

        if sim_line not in ('p', 'm'):

            print("ERROR: You have entered an invalid SIM Line choice.\n")
            print("Try again...")

            sim_line = input("Select SIM Line; Personal (p)/MMAWC-01 (m): ")

        else:

            if sim_line == 'p':

                sim_line_str = 'Personal'

            else:

                sim_line_str = 'MMAWC-01'

            sim_line_not_entered_yet = False

    print()
    print(f"Thank you. You have selected a valid SIM Line: {MAGENTA}{sim_line_str}{RESET}")
    print()

    return sim_line

def activate_phone_app():

    # Create tuple for position of the Phone app on the mac screen
    PHONE_POSITION = (700, 100)

    # Create tuple for the size of the Phone app on the mac screen
    PHONE_SIZE = (500, 700)

    # ======================================================
    # ACTIVATE PHONE APP
    # POSITION AND RESIZE PHONE APP WINDOW
    # ======================================================

    apple_script = f'''
    tell application "Phone"
        activate
    end tell

    tell application "System Events"

        tell process "Phone"

            set frontmost to true

            repeat until (count of windows) > 0
                delay 0.1
            end repeat

            set position of window 1 to {{{PHONE_POSITION[0]}, {PHONE_POSITION[1]}}}
            
            set size of window 1 to {{{PHONE_SIZE[0]}, {PHONE_SIZE[1]}}}

            set actualPosition to position of window 1
            
            set actualSize to size of window 1

            return "Position: " & actualPosition & " Size: " & actualSize

        end tell

    end tell
    '''

    subprocess.run(
        ["osascript", "-e", apple_script],
        capture_output=True,
        text=True
    )

    time.sleep(1.0)

    return

def open_keypad_on_phone_app():

    # ======================================================
    # NORMAL PHONE APP CONTROLS
    # ======================================================

    # Create tuple for the position of the KeyPad button on the Phone app window
    KEYPAD_BUTTON = (1070, 125)

    # Create tuple for the position of the green call button on the Phone app window
    CALL_BUTTON = (1072, 625)

    # ======================================================
    # OPEN PHONE KEYPAD
    # ======================================================

    pyautogui.click( KEYPAD_BUTTON, duration=0.4)

    time.sleep(0.5)

    return

def dial_free_entry_number(number, dial_status, sim_line_char, dialogues):

    # Create tuple for position of the Phone App SIM Line drop down list
    PHONE_APP_SIM_LINE_DDL = (1161, 455)

    # Create tuple for position of the Phone App Personal or P SIM Line option
    PHONE_APP_SIM_LINE_P_OPT = (1198, 484)

    # Create tuple for position of the Phone App MMAWC-01 or M SIM Line option
    PHONE_APP_SIM_LINE_M_OPT = (1198, 507)

    # Create tuple for position of the KeyPad SIM Line drop down list
    KEY_PAD_SIM_LINE_DDL = (939, 174)

    # Create tuple for position of the KeyPad Personal or P SIM Line option
    KEY_PAD_SIM_LINE_P_OPT = (963, 230)

    # Create tuple for position of the KeyPad MMAWC-01 or M SIM Line option
    KEY_PAD_SIM_LINE_M_OPT = (961, 253)

    # Create tuple for position of the dial button on the Phone app window
    GRAY_DIAL_BUTTON = (1175, 548)

    # Create tuple for position of the green call button on the screen
    GREEN_DIAL_BUTTON = (1072, 625)

    # Create dictionary of keypad button locations
    KEYPAD_BUTTONS = {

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

    # Create tuple for position of the most recent call on the screen
    # MOST_RECENT_CALL_BUTTON = (821, 398)

    # Create tuple for position of the in-call key pad button
    IN_CALL_KEY_PAD_BUTTON = (980, 130)

    # Create tuple for position of the in-call digit 1 button
    IN_CALL_DIGIT_1_BUTTON = (1136, 183)\

    # Create tuple for position of the in-call end call button
    IN_CALL_END_CALL_BUTTON = (1262, 87)

    phrase_is_detected = False

    def audio_callback(indata, frames, time_info, status):

        nonlocal phrase_is_detected

        dialogue_idx = 0

        phrase_idx = 0

        all_phrases_tested = False

        enough_indata_appended = False

        last_live_buffer = False

        # Loop through all the dialogues
        while not phrase_is_detected and not all_phrases_tested:

            # Get the next dialogue
            dialogue = dialogues[dialogue_idx]

            # Get the live call buffer for this current dialogue
            live_buffer = dialogue["action_phrases"][phrase_idx]["live_buffer"]

            # Get the length of the next live call buffer
            live_buffer_length = len(live_buffer)

            # Get the current reference audio phrase
            ref_phrase = dialogue["action_phrases"][phrase_idx]["ref"]

            # Get the length of the next reference audio phrase to be detected
            phrase_length = len(ref_phrase)

            # Is the live buffer length still less than the reference length
            if live_buffer_length < (phrase_length + BLOCK_SIZE):

                if not enough_indata_appended:

                    # Yes, so add the current audio block to the live buffer
                    live_buffer = np.concatenate((live_buffer, indata[:, 0].ravel()))

                    # Update original buffer
                    dialogue["action_phrases"][phrase_idx]["live_buffer"] = live_buffer

                else:

                    pass

            else:

                # Enough live call audio samples have been appended
                enough_indata_appended = True

            if enough_indata_appended:

                # No, so get the next target of live call audio samples
                target = live_buffer[ 0 : phrase_length ]

                # See if the reference audio sample is detected in the target
                detected = detect(ref_phrase, target)

                # Is the reference detected
                if detected:

                    # Yes, so indicate it
                    phrase_is_detected = True

                else:

                    if live_buffer_length == phrase_length:

                        last_live_buffer = True

                    else:

                        pass

                    # No, so delete the first audio sample frame from the live buffer
                    live_buffer = live_buffer[1:]

                    # Update original live buffer array
                    dialogue["action_phrases"][phrase_idx]["live_buffer"] = live_buffer

                if last_live_buffer:

                    all_phrases_tested = True

                else:

                    pass


        return

    #############################################################
    # Open the drop-down list on the Phone app to choose SIM Line
    #############################################################

    # Is the first time the free entry number is to be dialed?
    if dial_status:

        # Yes, so open the Key Pad of the phone app
        open_keypad_on_phone_app()

        time.sleep(1.0)

        # Select the Key Pad Drop Down List
        pyautogui.click( *KEY_PAD_SIM_LINE_DDL )

        time.sleep(1.0)

        if sim_line_char == 'p':

            # Select the Key Pad Personal SIM line option
            pyautogui.click( *KEY_PAD_SIM_LINE_P_OPT )

        else:

            # Select the MMAWC_01 SIM line option
            pyautogui.click( *KEY_PAD_SIM_LINE_M_OPT )

        time.sleep(1.0)

        # ======================================================
        # DIAL FREE ENTRY TELEPHONE NUMBER
        # ======================================================

        # Dial the number using the keypad buttons
        for digit in number:

            x, y = KEYPAD_BUTTONS[digit]

            pyautogui.click( x, y )

            time.sleep(0.1)

        time.sleep(1.0)

        # Click green call button
        pyautogui.click( *GREEN_DIAL_BUTTON )

        time.sleep(1.0)

    else:

        # Select the SIM line
        pyautogui.click( *PHONE_APP_SIM_LINE_DDL )

        time.sleep(1.0)

        if sim_line_char == 'p':

            # Select the Personal SIM line option
            pyautogui.click(*PHONE_APP_SIM_LINE_P_OPT)

        else:

            # Select the MMAWC_01 SIM line option
            pyautogui.click(*PHONE_APP_SIM_LINE_M_OPT)

        time.sleep(1.0)

        # No, so dial last number dialed
        pyautogui.click( *GRAY_DIAL_BUTTON )

        time.sleep(1.0)

    # Click the in-call key pad button
    pyautogui.click( *IN_CALL_KEY_PAD_BUTTON )

    time.sleep(2.0)

    # --------------------------------------------------
    # START LISTENING
    # --------------------------------------------------

    # Position the mouse pointer over the in-call digit 1 button
    pyautogui.moveTo( *IN_CALL_DIGIT_1_BUTTON )

    time.sleep(2.0)

    with sd.InputStream(
            device=BLACKHOLE_DEVICE,
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            callback=audio_callback,
            blocksize=BLOCK_SIZE
    ):

        try:

            while not phrase_is_detected :

                pass

        finally:

            print()
            print("SUCCESS| Phrase detected in live call audio!")
            print()




    # Click the in-call key pad button
    pyautogui.click( *IN_CALL_DIGIT_1_BUTTON )

    time.sleep(1)

    # Position the mouse pointer over the in-call end call button
    pyautogui.click( *IN_CALL_END_CALL_BUTTON )

    time.sleep(1.0)

    # Is this the first time a free entry call is being made?
    if dial_status:

        # Yes, so return False to indicate the following calls use the last recent number called
        return False

    else:

        # No, so return nothing as only repeat calls are being made
        return None

