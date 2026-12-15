import pyautogui
import time

print("Move the mouse to the centre of the '1' button.")
print("You have 10 seconds...")

time.sleep(10)

print("Mouse position:", pyautogui.position())
