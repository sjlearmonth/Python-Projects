import pyautogui, time

def get_screen_location(delay):

    print("Move the mouse pointer to the desired screen location.")

    for i in range(delay):

        print(f"\rYou have {delay - i} seconds to position the mouse pointer...", end="")

        time.sleep(1.0)

    print("Reading mouse pointer position...")

    print("Mouse pointer is located at :", pyautogui.position())

    return

