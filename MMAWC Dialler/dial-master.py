from utils_master import dial, get_competition_number

import tkinter as tk
import threading
import queue
import speech_recognition as sr

# 03723809204

# ==========================================================
# SETTINGS
# ==========================================================



PHRASE = "maximum"


# ==========================================================
# FIND BLACKHOLE AUDIO DEVICE
# ==========================================================

def find_blackhole_device():

    for index, name in enumerate(
        sr.Microphone.list_microphone_names()
    ):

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


# ==========================================================
# THREAD COMMUNICATION
# ==========================================================

update_queue = queue.Queue()

# Once this event is set, no further calls will be made

stop_dialling = threading.Event()

# This event is controlled by utils_01.py.
#
# It is SET when the call connects at 0:00.
# It is CLEARED at 0:20.
#
# Speech recognition only looks for "maximum"
# while this event is set.

listen_for_maximum = threading.Event()

# Set when the user clicks OK and the program is closing

program_closing = threading.Event()


# ==========================================================
# PRINT WELCOME MESSAGE
# ==========================================================

print()
print("---------------------------------------------------------")
print("Welcome to the Make Me A Winner Competition Entry Dialler")
print("---------------------------------------------------------")
print()


# ==========================================================
# GET COMPETITION ENTRY TELEPHONE NUMBER
# ==========================================================

competition_number = get_competition_number()

print("Thank you. You have entered a valid telephone number.")
print()


# ==========================================================
# COUNT COMPLETED CALLS
# ==========================================================

count = 0


# ==========================================================
# TKINTER POPUP
# ==========================================================

root = tk.Tk()

root.title("Competition Entries")
root.configure(bg="black")


# ----------------------------------------------------------
# Get screen dimensions
# ----------------------------------------------------------

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()


# ----------------------------------------------------------
# Window size
# ----------------------------------------------------------

window_width = int(screen_width * 0.45)
window_height = int(screen_height * 0.20)


# ----------------------------------------------------------
# Window position
# ----------------------------------------------------------

x = (screen_width - window_width) // 15
y = screen_height - 4 * window_height

root.geometry(
    f"{window_width}x{window_height}+{x}+{y}"
)


# ----------------------------------------------------------
# Keep popup above Phone window
# ----------------------------------------------------------

root.attributes("-topmost", True)


# ----------------------------------------------------------
# Heading
# ----------------------------------------------------------

title_display = tk.Label(
    root,
    text="Entries completed",
    font=("Courier New", 24, "normal"),
    fg="#00FF00",
    bg="black"
)

title_display.pack(
    pady=(10, 0)
)


# ----------------------------------------------------------
# Counter display
# ----------------------------------------------------------

display = tk.Label(
    root,
    text="0",
    font=("Courier New", 48, "bold"),
    fg="#00FF00",
    bg="black"
)

display.pack(
    expand=True,
    fill="both"
)


# ==========================================================
# ROUNDED BUTTON
# ==========================================================

def rounded_button(
    canvas,
    x1,
    y1,
    x2,
    y2,
    radius,
    text,
    command
):

    normal_colour = "#007AFF"
    hover_colour = "#3395FF"

    parts = []

    # ------------------------------------------------------
    # Top-left corner
    # ------------------------------------------------------

    parts.append(
        canvas.create_arc(
            x1,
            y1,
            x1 + 2 * radius,
            y1 + 2 * radius,
            start=90,
            extent=90,
            fill=normal_colour,
            outline=normal_colour
        )
    )

    # ------------------------------------------------------
    # Top-right corner
    # ------------------------------------------------------

    parts.append(
        canvas.create_arc(
            x2 - 2 * radius,
            y1,
            x2,
            y1 + 2 * radius,
            start=0,
            extent=90,
            fill=normal_colour,
            outline=normal_colour
        )
    )

    # ------------------------------------------------------
    # Bottom-left corner
    # ------------------------------------------------------

    parts.append(
        canvas.create_arc(
            x1,
            y2 - 2 * radius,
            x1 + 2 * radius,
            y2,
            start=180,
            extent=90,
            fill=normal_colour,
            outline=normal_colour
        )
    )

    # ------------------------------------------------------
    # Bottom-right corner
    # ------------------------------------------------------

    parts.append(
        canvas.create_arc(
            x2 - 2 * radius,
            y2 - 2 * radius,
            x2,
            y2,
            start=270,
            extent=90,
            fill=normal_colour,
            outline=normal_colour
        )
    )

    # ------------------------------------------------------
    # Horizontal centre
    # ------------------------------------------------------

    parts.append(
        canvas.create_rectangle(
            x1 + radius,
            y1,
            x2 - radius,
            y2,
            fill=normal_colour,
            outline=normal_colour
        )
    )

    # ------------------------------------------------------
    # Vertical centre
    # ------------------------------------------------------

    parts.append(
        canvas.create_rectangle(
            x1,
            y1 + radius,
            x2,
            y2 - radius,
            fill=normal_colour,
            outline=normal_colour
        )
    )

    # ------------------------------------------------------
    # Button text
    # ------------------------------------------------------

    text_id = canvas.create_text(
        (x1 + x2) // 2,
        (y1 + y2) // 2,
        text=text,
        font=("Arial", 18, "bold"),
        fill="white"
    )

    parts.append(text_id)

    # ------------------------------------------------------
    # Mouse enters
    # ------------------------------------------------------

    def mouse_enter(event):

        for item in parts:

            if item != text_id:

                canvas.itemconfig(
                    item,
                    fill=hover_colour,
                    outline=hover_colour
                )

    # ------------------------------------------------------
    # Mouse leaves
    # ------------------------------------------------------

    def mouse_leave(event):

        for item in parts:

            if item != text_id:

                canvas.itemconfig(
                    item,
                    fill=normal_colour,
                    outline=normal_colour
                )

    # ------------------------------------------------------
    # Mouse click
    # ------------------------------------------------------

    def mouse_click(event):

        command()

    # ------------------------------------------------------
    # Bind mouse events
    # ------------------------------------------------------

    for item in parts:

        canvas.tag_bind(
            item,
            "<Enter>",
            mouse_enter
        )

        canvas.tag_bind(
            item,
            "<Leave>",
            mouse_leave
        )

        canvas.tag_bind(
            item,
            "<Button-1>",
            mouse_click
        )


# ==========================================================
# CLOSE POPUP
# ==========================================================

def close_popup():

    print("OK clicked")

    program_closing.set()
    stop_dialling.set()
    listen_for_maximum.clear()

    root.quit()


# ==========================================================
# CREATE OK BUTTON
# ==========================================================

def create_ok_button(message):

    # ------------------------------------------------------
    # Keep popup on top
    # ------------------------------------------------------

    root.attributes(
        "-topmost",
        True
    )

    # ------------------------------------------------------
    # Remove counter
    # ------------------------------------------------------

    display.pack_forget()

    # ------------------------------------------------------
    # Change heading
    # ------------------------------------------------------

    title_display.config(
        text=message,
        font=("Courier New", 30, "normal")
    )

    title_display.pack(
        expand=True
    )

    # ------------------------------------------------------
    # Create button canvas
    # ------------------------------------------------------

    button_canvas = tk.Canvas(
        root,
        width=135,
        height=60,
        bg="black",
        highlightthickness=0
    )

    button_canvas.pack(
        pady=15
    )

    # ------------------------------------------------------
    # Create rounded OK button
    # ------------------------------------------------------

    rounded_button(
        button_canvas,
        7.5,
        7.5,
        127.5,
        52.5,
        15,
        "OK",
        close_popup
    )


# ==========================================================
# KEEP POPUP VISIBLE
# ==========================================================

def keep_popup_visible():

    if program_closing.is_set():
        return

    root.attributes("-topmost", True)

    root.after(
        500,
        keep_popup_visible
    )


# ==========================================================
# SPEECH RECOGNITION
# ==========================================================

def listen_for_maximum_thread():

    recognizer = sr.Recognizer()

    try:

        with sr.Microphone(
            device_index=BLACKHOLE_DEVICE,
            sample_rate=48000
        ) as source:

            print("-----------------------------------------")
            print("Speech recognition ready")
            print(f'Phrase: "{PHRASE}"')
            print("-----------------------------------------")
            print()

            # BlackHole is digitally routed audio.
            # Do not perform ambient microphone calibration.

            recognizer.energy_threshold = 100
            recognizer.dynamic_energy_threshold = True

            while not stop_dialling.is_set():

                # --------------------------------------------------
                # Recognition is disabled except during 0:00-0:20
                # of each connected call.
                # --------------------------------------------------

                if not listen_for_maximum.is_set():

                    program_closing.wait(0.05)

                    continue

                # --------------------------------------------------
                # We are now inside the recognition window.
                # --------------------------------------------------

                try:

                    try:

                        audio = recognizer.listen(
                            source,
                            timeout=1,
                            phrase_time_limit=4
                        )

                    except sr.WaitTimeoutError:

                        continue

                    # --------------------------------------------------
                    # The 20-second window might have ended while
                    # recognizer.listen() was collecting the audio.
                    #
                    # If so, discard it.
                    # --------------------------------------------------

                    if not listen_for_maximum.is_set():
                        continue

                    text = recognizer.recognize_google(
                        audio
                    ).lower()

                    # Check again because recognize_google() itself
                    # takes some time.

                    if not listen_for_maximum.is_set():
                        continue

                    print(
                        f'Heard: "{text}"'
                    )

                    # --------------------------------------------------
                    # Check for target phrase
                    # --------------------------------------------------

                    if PHRASE in text:

                        print()
                        print("***************************************")
                        print("PHRASE DETECTED!")
                        print(f'"{PHRASE}"')
                        print("***************************************")
                        print()

                        # Disable recognition immediately

                        listen_for_maximum.clear()

                        # Prevent another call from starting

                        stop_dialling.set()

                        # Tell Tkinter

                        update_queue.put(
                            ("MAXIMUM", text)
                        )

                        return

                except sr.UnknownValueError:

                    # Audio was present but Google could not
                    # understand it.

                    pass

                except sr.RequestError as error:

                    print()
                    print(
                        "Speech recognition error:",
                        error
                    )

                    stop_dialling.set()
                    listen_for_maximum.clear()

                    update_queue.put(
                        (
                            "SPEECH_ERROR",
                            str(error)
                        )
                    )

                    return

    except Exception as error:

        print()
        print(
            "Unable to start speech recognition:",
            error
        )

        stop_dialling.set()
        listen_for_maximum.clear()

        update_queue.put(
            (
                "SPEECH_ERROR",
                str(error)
            )
        )


# ==========================================================
# MAKE PHONE CALLS
# ==========================================================

def make_calls():

    entry = 0

    # ------------------------------------------------------
    # Continue indefinitely until maximum is detected
    # ------------------------------------------------------

    while not stop_dialling.is_set():

        if program_closing.is_set():
            break

        print()
        print("-----------------------------------------")
        print(
            f"Making competition entry call {entry + 1}"
        )
        print("-----------------------------------------")

        # --------------------------------------------------
        # Make phone call
        #
        # utils_01.py controls listen_for_maximum:
        #
        # 0:00  -> SET
        # 0:20  -> CLEAR
        # 0:46  -> press 1
        # 0:58  -> end call
        # --------------------------------------------------

        reason = dial(
            competition_number,
            stop_dialling,
            listen_for_maximum
        )

        # --------------------------------------------------
        # MAXIMUM was detected
        # --------------------------------------------------

        if reason == "maximum":

            print()
            print("Maximum reached.")
            print("No further calls will be made.")

            break

        # --------------------------------------------------
        # Normal completed entry call
        # --------------------------------------------------

        if reason == "58_seconds":

            entry += 1

            update_queue.put(
                ("COUNT", entry)
            )

        # --------------------------------------------------
        # Do not start another call if stopping
        # --------------------------------------------------

        if stop_dialling.is_set():
            break

        if program_closing.is_set():
            break

        # --------------------------------------------------
        # Wait 2 seconds before next call
        # --------------------------------------------------

        if stop_dialling.wait(
            timeout=2
        ):
            break

    # ------------------------------------------------------
    # Dialling loop has stopped
    # ------------------------------------------------------

    update_queue.put(
        ("CALL_THREAD_STOPPED", None)
    )


# ==========================================================
# CHECK FOR TKINTER UPDATES
# ==========================================================

def check_for_updates():

    global count

    try:

        while True:

            message_type, value = (
                update_queue.get_nowait()
            )

            # ==================================================
            # COMPLETED CALL
            # ==================================================

            if message_type == "COUNT":

                count = value

                if count == 1:

                    entry_string = (
                        "1 entry made."
                    )

                else:

                    entry_string = (
                        f"{count} entries made."
                    )

                print(
                    entry_string
                )

                display.config(
                    text=str(count)
                )

            # ==================================================
            # MAXIMUM PHRASE DETECTED
            # ==================================================

            elif message_type == "MAXIMUM":

                print()
                print("=========================================")
                print("MAXIMUM NUMBER OF ENTRIES DETECTED")
                print("NO FURTHER CALLS WILL BE MADE")
                print("=========================================")
                print()

                create_ok_button(
                    "Maximum entries reached"
                )

                return

            # ==================================================
            # SPEECH RECOGNITION ERROR
            # ==================================================

            elif message_type == "SPEECH_ERROR":

                print()
                print(
                    "Dialling stopped because speech "
                    "recognition is unavailable."
                )
                print()

                create_ok_button(
                    "Speech recognition error"
                )

                return

            # ==================================================
            # CALL THREAD STOPPED
            # ==================================================

            elif message_type == "CALL_THREAD_STOPPED":

                pass

    except queue.Empty:

        pass

    # ----------------------------------------------------------
    # Check again in 100 ms
    # ----------------------------------------------------------

    if not program_closing.is_set():

        root.after(
            100,
            check_for_updates
        )


# ==========================================================
# START SPEECH RECOGNITION THREAD
# ==========================================================

speech_thread = threading.Thread(
    target=listen_for_maximum_thread,
    daemon=True
)

speech_thread.start()


# ==========================================================
# START CALL THREAD
# ==========================================================

call_thread = threading.Thread(
    target=make_calls,
    daemon=True
)

call_thread.start()


# ==========================================================
# START TKINTER UPDATE CHECKING
# ==========================================================

root.after(
    100,
    check_for_updates
)


# ==========================================================
# KEEP POPUP ABOVE PHONE WINDOW
# ==========================================================

keep_popup_visible()


# ==========================================================
# RUN TKINTER
# ==========================================================

root.mainloop()


# ==========================================================
# SHUTDOWN
# ==========================================================

program_closing.set()
stop_dialling.set()
listen_for_maximum.clear()

root.destroy()

print()
print("Program finished.")