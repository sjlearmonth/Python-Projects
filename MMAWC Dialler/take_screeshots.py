import pyautogui
import time
import os

# --------------------------------------------------
# Region to capture
# --------------------------------------------------

REGION = (1100, 65, 92, 71)

# --------------------------------------------------
# Create timer_frames directory alongside this script
# --------------------------------------------------

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "timer_frames")

os.makedirs(OUTPUT_DIR, exist_ok=True)

print()
print("Script directory:")
print(SCRIPT_DIR)

print()
print("Saving screenshots to:")
print(OUTPUT_DIR)

print()
print("Directory exists:", os.path.isdir(OUTPUT_DIR))

# --------------------------------------------------
# Capture timer frames
# --------------------------------------------------

print()
print("Capturing timer frames...")
print()

for i in range(50):

    filename = os.path.join(
        OUTPUT_DIR,
        f"timer_{i:02d}.png"
    )

    # Take screenshot
    image = pyautogui.screenshot(region=REGION)

    # Save screenshot explicitly
    image.save(filename)

    # Confirm that the file really exists
    if os.path.isfile(filename):
        print(f"Saved: {filename}")
    else:
        print(f"FAILED: {filename}")

    time.sleep(0.2)

print()
print("Finished.")
