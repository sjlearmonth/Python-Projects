from utils import dial, get_competition_number, get_number_of_entries
import time
import tkinter as tk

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

# Window size = approximately 20% of screen width/height
window_width = int(screen_width * 0.30)
window_height = int(screen_height * 0.20)

# Center the window
x = (screen_width - window_width) // 15
y = (screen_height - 2 * window_height)

root.geometry(f"{window_width}x{window_height}+{x}+{y}")

# Keep window above other windows
root.attributes("-topmost", True)

display = tk.Label(
    root,
    text=f"1 of {maximum_number_of_entries}",
    font=("Courier New", 48, "bold"),
    fg="#00FF00",
    bg="black"
)

display.pack(expand=True, fill="both")

root.update()

for entry in range(maximum_number_of_entries):

    dial(competition_number)

    count += 1

    if count == 1:

        entry_str = f"{count} entry"

    else:

        entry_str = f"{count} entries"

    print(f"{entry_str} made; {maximum_number_of_entries - count} left.")

    display.config(text=f"{count} of {maximum_number_of_entries}")

    root.update()

    time.sleep(2)



