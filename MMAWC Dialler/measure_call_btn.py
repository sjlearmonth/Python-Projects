import pyautogui
import time

print("Move the mouse to the CENTRE of the green Call button.")
print("You have 5 seconds...")

time.sleep(5)

print("Call button position:", pyautogui.position())