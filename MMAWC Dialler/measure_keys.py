import pyautogui
import time

key = "Backspace"

print()
print(f"Move the mouse to the CENTRE of the '{key}' key.")
print("You have 10 seconds...")

time.sleep(10)

position = pyautogui.position()
key_position = (position.x, position.y)

print(f"{key}: ({position.x}, {position.y})")

