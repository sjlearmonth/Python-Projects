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

root.title("Entries Complete")

root.configure(bg="black")


# Get screen dimensions

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()


# Window size

window_width = int(screen_width * 0.30)
window_height = int(screen_height * 0.20)


# Position window

x = (screen_width - window_width) // 2
y = (screen_height - window_height) // 2


root.geometry(
    f"{window_width}x{window_height}+{x}+{y}"
)


# Keep window above other windows

root.attributes("-topmost", True)


# ---------------------------------------------------------
# Create display
# ---------------------------------------------------------

display = tk.Label(
    root,
    text=f"{count} of {maximum_number_of_entries}",
    font=("Courier New", 48, "bold"),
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

            # Get the latest completed count

            count = update_queue.get_nowait()


            # Print progress

            if count == 1:
                entry_str = f"{count} entry"
            else:
                entry_str = f"{count} entries"


            print(
                f"{entry_str} made; "
                f"{maximum_number_of_entries - count} left."
            )


            # Update popup

            display.config(
                text=f"{count} of {maximum_number_of_entries}"
            )

    except queue.Empty:

        pass


    # Check again in 100 milliseconds

    root.after(100, check_for_updates)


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