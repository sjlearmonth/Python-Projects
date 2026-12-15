import pyautogui
import time

keypad = {
    "1": (906, 271),
    "2": (1006, 271),
    "3": (1099, 271),

    "4": (906, 353),
    "5": (1006, 353),
    "6": (1099, 353),

    "7": (906, 433),
    "8": (1005, 433),
    "9": (1098, 433),

    "*": (906, 518),
    "0": (1002, 518),
    "#": (1096, 518),
}

print("Starting keypad test in 10 seconds...")
time.sleep(10)

for digit in ["1", "2", "3"]:
    print(f"Clicking {digit}")
    pyautogui.click(*keypad[digit])
    time.sleep(1)
