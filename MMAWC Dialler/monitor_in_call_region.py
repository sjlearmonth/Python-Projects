import pyautogui
import time

def wait_for_call_connected():

    print("Waiting for call to connect...")

    while True:

        try:

            match = pyautogui.locateOnScreen(
                "call_start_time_at_000.png",
                confidence=0.95
            )

            if match is not None:

                print("Image detected!")
                print(f"Left:   {match.left}")
                print(f"Top:    {match.top}")
                print(f"Width:  {match.width}")
                print(f"Height: {match.height}")

                centre = pyautogui.center(match)

                print(f"Centre: x={centre.x}, y={centre.y}")

                connected_time = time.perf_counter()

                return connected_time

        except pyautogui.ImageNotFoundException:

            pass

        time.sleep(0.01)

