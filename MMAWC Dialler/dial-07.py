from utils import dial, get_competition_number, get_number_of_entries
import time
import tkinter as tk
import threading
import queue

KEYPAD_NUMBERS = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]

# ------------------------------------------------------------------
# Print welcome message
# ------------------------------------------------------------------

print()
print("---------------------------------------------------------")
print("Welcome to the Make Me A Winner Competition Entry Dialler")
print("---------------------------------------------------------")
print()

# ------------------------------------------------------------------
# Get competition entry telephone number
# ------------------------------------------------------------------

competition_number = get_competition_number()

print("Thank you. You have entered a valid telephone number.\n")

# ------------------------------------------------------------------
# Get maximum number of competition entries
# ------------------------------------------------------------------

maximum_number_of_entries = int(get_number_of_entries())

count = 0

# ==========================================================
# TKINTER POPUP
# ==========================================================

root = tk.Tk()

root.title("Entries Complete")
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
y = (screen_height - 2 * window_height)

root.geometry(
    f"{window_width}x{window_height}+{x}+{y}"
)


# ----------------------------------------------------------
# Keep popup above the Phone window
# ----------------------------------------------------------

root.attributes("-topmost", True)

# ----------------------------------------------------------
# "Entries completed" heading
# ----------------------------------------------------------

title_display = tk.Label(
    root,
    text="Entries completed",
    font=("Courier New", 24, "normal"),
    fg="#00FF00",
    bg="black"
)

title_display.pack(pady=(10, 0))

# ----------------------------------------------------------
# Counter display
# ----------------------------------------------------------

display = tk.Label(
    root,
    text=f"{count} of {maximum_number_of_entries}",
    font=("Courier New", 48, "bold"),
    fg="#00FF00",
    bg="black"
)

display.pack(expand=True, fill="both")

# ----------------------------------------------------------
# Queue for communication between call thread and Tkinter
# ----------------------------------------------------------
update_queue = queue.Queue()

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

    parts.append(canvas.create_arc(
        x1,
        y1,
        x1 + 2 * radius,
        y1 + 2 * radius,
        start=90,
        extent=90,
        fill=normal_colour,
        outline=normal_colour
    ))


    # ------------------------------------------------------
    # Top-right corner
    # ------------------------------------------------------

    parts.append(canvas.create_arc(
        x2 - 2 * radius,
        y1,
        x2,
        y1 + 2 * radius,
        start=0,
        extent=90,
        fill=normal_colour,
        outline=normal_colour
    ))


    # ------------------------------------------------------
    # Bottom-left corner
    # ------------------------------------------------------

    parts.append(canvas.create_arc(
        x1,
        y2 - 2 * radius,
        x1 + 2 * radius,
        y2,
        start=180,
        extent=90,
        fill=normal_colour,
        outline=normal_colour
    ))


    # ------------------------------------------------------
    # Bottom-right corner
    # ------------------------------------------------------

    parts.append(canvas.create_arc(
        x2 - 2 * radius,
        y2 - 2 * radius,
        x2,
        y2,
        start=270,
        extent=90,
        fill=normal_colour,
        outline=normal_colour
    ))


    # ------------------------------------------------------
    # Horizontal centre
    # ------------------------------------------------------

    parts.append(canvas.create_rectangle(
        x1 + radius,
        y1,
        x2 - radius,
        y2,
        fill=normal_colour,
        outline=normal_colour
    ))


    # ------------------------------------------------------
    # Vertical centre
    # ------------------------------------------------------

    parts.append(canvas.create_rectangle(
        x1,
        y1 + radius,
        x2,
        y2 - radius,
        fill=normal_colour,
        outline=normal_colour
    ))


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
    # Bind events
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
# CREATE OK BUTTON
# ==========================================================

def close_popup():

    root.quit()


def create_ok_button():

    # ------------------------------------------------------
    # Keep popup on top
    # ------------------------------------------------------

    root.attributes("-topmost", True)


    # ------------------------------------------------------
    # Remove counter
    # ------------------------------------------------------

    display.pack_forget()


    # ------------------------------------------------------
    # Change heading
    # ------------------------------------------------------

    title_display.config(
        text="All entries made",
        font=("Courier New", 36, "normal")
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

    root.attributes("-topmost", True)

    # IMPORTANT:
    # We do NOT call:
    #
    # root.focus_force()
    # root.focus_set()
    #
    # Therefore we do not deliberately give the popup
    # keyboard focus.

    root.after(
        500,
        keep_popup_visible
    )


# ==========================================================
# MAKE PHONE CALLS
# ==========================================================

def make_calls():

    for entry in range(maximum_number_of_entries):

        # --------------------------------------------------
        # Make phone call
        # --------------------------------------------------

        dial(competition_number)


        # --------------------------------------------------
        # Call has completely finished
        # --------------------------------------------------

        completed_count = entry + 1


        # --------------------------------------------------
        # Tell Tkinter about completed call
        # --------------------------------------------------

        update_queue.put(
            ("COUNT", completed_count)
        )


        # --------------------------------------------------
        # Wait before next call
        # --------------------------------------------------

        time.sleep(2)


    # ------------------------------------------------------
    # ALL CALLS HAVE NOW FINISHED
    # ------------------------------------------------------

    update_queue.put(
        ("FINISHED", None)
    )


# ==========================================================
# CHECK FOR UPDATES
# ==========================================================

def check_for_updates():

    global count

    try:

        while True:

            message_type, value = update_queue.get_nowait()


            # ==================================================
            # Completed call
            # ==================================================

            if message_type == "COUNT":

                count = value


                # --------------------------------------------------
                # Print progress
                # --------------------------------------------------

                if count == 1:

                    entry_str = f"{count} entry"

                else:

                    entry_str = f"{count} entries"


                print(
                    f"{entry_str} made; "
                    f"{maximum_number_of_entries - count} left."
                )


                # --------------------------------------------------
                # Update popup
                # --------------------------------------------------

                display.config(
                    text=f"{count} of {maximum_number_of_entries}"
                )


            # ==================================================
            # All calls finished
            # ==================================================

            elif message_type == "FINISHED":

                print()
                print("All entries have been made.")


                # --------------------------------------------------
                # Show final message and OK button
                # --------------------------------------------------

                create_ok_button()


                return


    except queue.Empty:

        pass


    # ----------------------------------------------------------
    # Check again in 100 ms
    # ----------------------------------------------------------

    root.after(
        100,
        check_for_updates
    )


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
# TKINTER EVENT LOOP HAS NOW STOPPED
# ==========================================================

root.destroy()


# ==========================================================
# MAKE SURE CALL THREAD HAS FINISHED
# ==========================================================

call_thread.join()
