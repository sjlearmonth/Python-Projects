import tkinter as tk

TOTAL = 250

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

# ---------------------------------------------------------
# Counter display
# ---------------------------------------------------------

display = tk.Label(
    root,
    text="1 of 250",
    font=("Courier New", 48, "bold"),
    fg="#00FF00",
    bg="black"
)

display.pack(expand=True, fill="both")


# ---------------------------------------------------------
# Function to update the counter
# ---------------------------------------------------------

counter = 1


def update_counter():

    global counter

    display.config(text=f"{counter} of {TOTAL}")

    if counter < TOTAL:
        counter += 1
        root.after(1000, update_counter)


# ---------------------------------------------------------
# Start the counter
# ---------------------------------------------------------

update_counter()

root.mainloop()