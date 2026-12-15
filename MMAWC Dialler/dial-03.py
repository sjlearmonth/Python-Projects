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

# --------------------------------------
# Get competition entry telephone number
# --------------------------------------

competition_number = get_competition_number()

print("Thank you. You have entered a valid telephone number.\n")

# -----------------------------------------
# Get maximum number of competition entries
# -----------------------------------------

maximum_number_of_entries = int(get_number_of_entries())

count = 0

# ---------------------------------------------------------
# Create the popup window
# ---------------------------------------------------------

root = tk.Tk()

root.title("Call Entries Completed")

root.configure(bg="black")

# Get screen dimensions

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

# Window size

window_width = int(screen_width * 0.45)
window_height = int(screen_height * 0.25)

# Position window

x = (screen_width - window_width) // 15
y = (screen_height - 2 * window_height)

root.geometry(
    f"{window_width}x{window_height}+{x}+{y}"
)


# Keep window above other windows

root.attributes("-topmost", False)

# ---------------------------------------------------------
# Create display
# ---------------------------------------------------------

display = tk.Label(
    root,
    text=f"Entries completed\n\n{count} of {maximum_number_of_entries}",
    font=("Courier New", 36, "normal"),
    fg="#00FF00",
    bg="black"
)

display.pack(expand=True, fill="both")

# ---------------------------------------------------------
# Queue used to communicate with Tkinter
# ---------------------------------------------------------

update_queue = queue.Queue()


# ---------------------------------------------------------
# Function that performs the calls
# ---------------------------------------------------------

def make_calls():

    for entry in range(maximum_number_of_entries):

        # Make the phone call

        dial(competition_number)


        # Call has finished

        completed_count = entry + 1


        # Send completed count to Tkinter

        update_queue.put(completed_count)


        # Wait 2 seconds before next call

        time.sleep(2)


# ---------------------------------------------------------
# Function run by Tkinter to check for updates
# ---------------------------------------------------------

def check_for_updates():

    global count

    try:

        while True:

            count = update_queue.get_nowait()

            if count == 1:
                entry_str = f"{count} entry"
            else:
                entry_str = f"{count} entries"

            print(
                f"{entry_str} made; "
                f"{maximum_number_of_entries - count} left."
            )

            # -------------------------------------------------
            # Check if all calls are complete
            # -------------------------------------------------

            if count >= maximum_number_of_entries:

                # Put popup back on top
                root.attributes("-topmost", True)

                # Replace counter with final message
                display.config(
                    text="All entries made",
                    font=("Courier New", 36, "normal")
                )

                # Create OK button
                ok_button = tk.Button(
                    root,
                    text="OK",
                    font=("Arial", 24, "bold"),
                    fg="white",
                    bg="#007AFF",
                    activeforeground="white",
                    activebackground="#005FCC",
                    relief="flat",
                    bd=0,
                    padx=40,
                    pady=10,
                    cursor="hand2",
                    command=root.destroy
                )

                ok_button.pack(pady=10)

                return

            # -------------------------------------------------
            # Update counter
            # -------------------------------------------------

            display.config(
                text=f"Entries completed\n\n{count} of {maximum_number_of_entries}"
            )

    except queue.Empty:
        pass

    # Check for another completed call in 100 ms
    root.after(100, check_for_updates)

def rounded_button(
        canvas,
        x1,
        y1,
        x2,
        y2,
        radius,
        text,
        command):

    normal_colour = "#007AFF"
    hover_colour = "#3395FF"

    # -------------------------------------------------
    # Draw the rounded button
    # -------------------------------------------------

    parts = []

    # Top-left corner
    parts.append(canvas.create_arc(
        x1, y1,
        x1 + 2 * radius,
        y1 + 2 * radius,
        start=90,
        extent=90,
        fill=normal_colour,
        outline=normal_colour
    ))

    # Top-right corner
    parts.append(canvas.create_arc(
        x2 - 2 * radius, y1,
        x2, y1 + 2 * radius,
        start=0,
        extent=90,
        fill=normal_colour,
        outline=normal_colour
    ))

    # Bottom-left corner
    parts.append(canvas.create_arc(
        x1, y2 - 2 * radius,
        x1 + 2 * radius, y2,
        start=180,
        extent=90,
        fill=normal_colour,
        outline=normal_colour
    ))

    # Bottom-right corner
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

    # Horizontal centre
    parts.append(canvas.create_rectangle(
        x1 + radius,
        y1,
        x2 - radius,
        y2,
        fill=normal_colour,
        outline=normal_colour
    ))

    # Vertical centre
    parts.append(canvas.create_rectangle(
        x1,
        y1 + radius,
        x2,
        y2 - radius,
        fill=normal_colour,
        outline=normal_colour
    ))

    # -------------------------------------------------
    # Button text
    # -------------------------------------------------

    text_id = canvas.create_text(
        (x1 + x2) // 2,
        (y1 + y2) // 2,
        text=text,
        font=("Arial", 22, "bold"),
        fill="white"
    )

    parts.append(text_id)


    # -------------------------------------------------
    # Mouse enters button
    # -------------------------------------------------

    def mouse_enter(event):

        for item in parts:
            if item != text_id:
                canvas.itemconfig(
                    item,
                    fill=hover_colour,
                    outline=hover_colour
                )


    # -------------------------------------------------
    # Mouse leaves button
    # -------------------------------------------------

    def mouse_leave(event):

        for item in parts:
            if item != text_id:
                canvas.itemconfig(
                    item,
                    fill=normal_colour,
                    outline=normal_colour
                )


    # -------------------------------------------------
    # Button clicked
    # -------------------------------------------------

    def mouse_click(event):

        command()


    # -------------------------------------------------
    # Bind events to EVERY part of the button
    # -------------------------------------------------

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

# ---------------------------------------------------------
# Start the call thread
# ---------------------------------------------------------

call_thread = threading.Thread(
    target=make_calls,
    daemon=True
)

call_thread.start()


# ---------------------------------------------------------
# Start checking for completed calls
# ---------------------------------------------------------

root.after(100, check_for_updates)


# ---------------------------------------------------------
# Keep Tkinter running
# ---------------------------------------------------------

root.mainloop()
