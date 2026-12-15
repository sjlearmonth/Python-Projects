import pyautogui
import time

print("Move the mouse to the centre of the Keypad button.")
print("You have 10 seconds...")
time.sleep(10)

print("Keypad button:", pyautogui.position())
