import subprocess
import time
import pyautogui

# Activate Phone
subprocess.run([
    "osascript",
    "-e",
    'tell application "Phone" to activate'
])

time.sleep(2)

# Send the keyboard shortcut for Keypad
pyautogui.hotkey("command", "2")

time.sleep(2)

print("Test complete.")
