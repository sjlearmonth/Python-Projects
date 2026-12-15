from pynput import mouse
import time
points = []


def on_click(x, y, button, pressed):

    if not pressed:
        return

    points.append((x, y))

    if len(points) == 1:

        print(f"Top-left:     x={x}, y={y}")
        print("Now click the bottom-right corner.")

    elif len(points) == 2:

        x1, y1 = points[0]
        x2, y2 = points[1]

        width = x2 - x1
        height = y2 - y1

        print()
        print(f"Bottom-right: x={x2}, y={y2}")
        print(f"Width:        {width}")
        print(f"Height:       {height}")

        print()
        print("PyAutoGUI region:")
        print(f"REGION = ({x1}, {y1}, {width}, {height})")

        return False


for t in range(20):

    print(f"\rClick the TOP-LEFT corner of the area in {20 - t} seconds", end="")

    time.sleep(1)

with mouse.Listener(on_click=on_click) as listener:
    listener.join()