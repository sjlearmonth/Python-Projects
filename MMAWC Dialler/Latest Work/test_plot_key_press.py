import sys
import matplotlib.pyplot as plt
import numpy as np

def on_press(event):

    global key_is_not_pressed

    if event.key == 'x':

        key_is_not_pressed = False

    return

key_is_not_pressed = True

fig, ax = plt.subplots()

fig.canvas.mpl_connect('key_press_event', on_press)

while True:

    ax.plot(np.random.rand(12), np.random.rand(12))

    while key_is_not_pressed:

        plt.pause(0.01)

    key_is_not_pressed = True



