import pyautogui
import time

print("Moving mouse to the 1 key in 10 seconds...")
time.sleep(10)

pyautogui.moveTo(910, 271, duration=1)

print("Mouse moved.")
time.sleep(5)
