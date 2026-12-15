from utils_master import dial, get_competition_number

import speech_recognition as sr
import tkinter as tk
import threading
import queue

# ============================================================
# SETTINGS
# ============================================================

# 03723809204

PHRASE = "maximum"

# ============================================================
# THREAD COMMUNICATION
# ============================================================

update_queue = queue.Queue()

# Set when "maximum" has been detected.
# Once set, no more calls should be made.
stop_dialling = threading.Event()

# Controls whether the speech recogniser is currently allowed
# to look for "maximum".
#
# utils.py will set this at 0:00 and clear it at 0:20.
listen_for_maximum = threading.Event()

# Set when the user closes the popup.
program_closing = threading.Event()


# ============================================================
# FIND BLACKHOLE AUDIO DEVICE
# ============================================================

def find_blackhole_device():

    print("Searching for BlackHole audio device...")

    microphones = sr.Microphone.list_microphone_names()

    for index, name in enumerate(microphones):

        if "blackhole" in name.lower():

            print(
                f"BlackHole audio device: "
                f"{index} ({name})"
            )

            return index

    raise RuntimeError(
        "BlackHole audio device not found."
    )


BLACKHOLE_DEVICE = find_blackhole_device()


# ============================================================
# SPEECH RECOGNITION THREAD
# ============================================================

def speech_recognition_thread():

    recognizer = sr.Recognizer()

    with sr.Microphone(
        device_index=BLACKHOLE_DEVICE,
        sample_rate=48000
    ) as source:

        print("Speech recogniser started.")

        recognizer.energy_threshold = 100
        recognizer.dynamic_energy_threshold = True

        while not program_closing.is_set():

            # ------------------------------------------------
            # Do nothing unless we are inside the 0-20 second
            # recognition window.
            # ------------------------------------------------

            if not listen_for_maximum.is_set():

                # Wait briefly rather than spinning continuously
                program_closing.wait(0.05)

                continue

            # ------------------------------------------------
            # Listen to incoming call audio
            # ------------------------------------------------

            try:

                audio = recognizer.listen(
                    source,
                    timeout=1,
                    phrase_time_limit=4
                )

                # The recognition window may have ended while
                # audio was being collected.
                if not listen_for_maximum.is_set():
                    continue

                text = recognizer.recognize_google(
                    audio
                ).lower()

                print("Heard:", text)

                # --------------------------------------------
                # Look for "maximum"
                # --------------------------------------------

                if PHRASE in text:

                    # Check again to ensure that recognition
                    # is still inside the 0-20 second window.
                    if listen_for_maximum.is_set():

                        print()
                        print("MAXIMUM DETECTED!")
                        print()

                        stop_dialling.set()

                        update_queue.put(
                            ("MAXIMUM", text)
                        )

            except sr.WaitTimeoutError:
                pass

            except sr.UnknownValueError:
                pass

            except sr.RequestError as e:

                print(
                    "Speech recognition error:",
                    e
                )

                program_closing.wait(1)


# ============================================================
# MAKE CALLS
# ============================================================

def make_calls(competition_number):

    completed_calls = 0

    while not stop_dialling.is_set():

        if program_closing.is_set():
            break

        print()
        print("----------------------------------------")
        print(f"Starting call {completed_calls + 1}")
        print("----------------------------------------")
        print()

        # ----------------------------------------------------
        # dial() now:
        #
        #   Detects connected call at 0:00
        #
        #   0 - 20 seconds:
        #       Enables listen_for_maximum
        #
        #   If maximum detected:
        #       Ends call immediately
        #       Returns "maximum"
        #
        #   At 20 seconds:
        #       Disables listen_for_maximum
        #
        #   At 46 seconds:
        #       Presses 1
        #
        #   At 58 seconds:
        #       Ends call
        #       Returns "58_seconds"
        # ----------------------------------------------------

        reason = dial(
            competition_number,
            stop_dialling,
            listen_for_maximum
        )

        if reason == "maximum":

            print()
            print("Maximum entries reached.")
            print("No further calls will be made.")

            break

        if reason == "58_seconds":

            completed_calls += 1

            print()
            print(
                f"Completed calls: "
                f"{completed_calls}"
            )

            update_queue.put(
                ("COUNT", completed_calls)
            )

        if program_closing.is_set():
            break

    print()
    print("Dialling thread finished.")


# ============================================================
# TKINTER POPUP
# ============================================================

root = tk.Tk()

root.title(
    "Make Me A Winner Competition Entry Dialler"
)

root.geometry("700x350")

root.attributes(
    "-topmost",
    True
)


# ============================================================
# MAIN MESSAGE
# ============================================================

message_label = tk.Label(
    root,
    text="Competition Entry Dialler",
    font=("Arial", 28, "bold")
)

message_label.pack(
    pady=(50, 20)
)


# ============================================================
# CALL COUNT
# ============================================================

count_label = tk.Label(
    root,
    text="Completed calls: 0",
    font=("Arial", 24)
)

count_label.pack(
    pady=15
)


# ============================================================
# STATUS
# ============================================================

status_label = tk.Label(
    root,
    text="Dialling...",
    font=("Arial", 20)
)

status_label.pack(
    pady=10
)


# ============================================================
# CLOSE BUTTON
# ============================================================

def close_popup():

    print("OK clicked")

    program_closing.set()
    stop_dialling.set()

    # Ensure recognition is disabled
    listen_for_maximum.clear()

    root.quit()


ok_button = tk.Button(
    root,
    text="OK",
    font=("Arial", 18, "bold"),
    padx=30,
    pady=8,
    command=close_popup
)

ok_button.pack(
    pady=20
)


# ============================================================
# PROCESS THREAD MESSAGES
# ============================================================

def process_queue():

    try:

        while True:

            message = update_queue.get_nowait()

            message_type = message[0]

            # --------------------------------------------
            # Completed call
            # --------------------------------------------

            if message_type == "COUNT":

                count = message[1]

                count_label.config(
                    text=f"Completed calls: {count}"
                )

            # --------------------------------------------
            # Maximum detected
            # --------------------------------------------

            elif message_type == "MAXIMUM":

                heard_text = message[1]

                status_label.config(
                    text="Maximum entries reached"
                )

                print(
                    f'Recognised: "{heard_text}"'
                )

    except queue.Empty:
        pass

    if not program_closing.is_set():

        root.after(
            100,
            process_queue
        )


# ============================================================
# KEEP WINDOW VISIBLE
# ============================================================

def keep_popup_visible():

    if program_closing.is_set():
        return

    root.attributes(
        "-topmost",
        True
    )

    root.after(
        500,
        keep_popup_visible
    )


# ============================================================
# START PROGRAM
# ============================================================

print()
print(
    "---------------------------------------------------------"
)
print(
    "Welcome to the Make Me A Winner Competition Entry Dialler"
)
print(
    "---------------------------------------------------------"
)
print()


# ------------------------------------------------------------
# Get competition telephone number
# ------------------------------------------------------------

competition_number = get_competition_number()

print()
print(
    "Thank you. You have entered a valid telephone number."
)
print()


# ------------------------------------------------------------
# Start speech recognition thread
# ------------------------------------------------------------

speech_thread = threading.Thread(
    target=speech_recognition_thread,
    daemon=True
)

speech_thread.start()


# ------------------------------------------------------------
# Start call thread
# ------------------------------------------------------------

call_thread = threading.Thread(
    target=make_calls,
    args=(competition_number,),
    daemon=True
)

call_thread.start()


# ------------------------------------------------------------
# Start Tkinter processing
# ------------------------------------------------------------

root.after(
    100,
    process_queue
)

root.after(
    500,
    keep_popup_visible
)

root.mainloop()


# ============================================================
# SHUTDOWN
# ============================================================

program_closing.set()
stop_dialling.set()
listen_for_maximum.clear()

root.destroy()

print()
print("Program finished.")
