
import tkinter as tk

from weight_recorder_gui import WeightRecorderGUI


def main():

    root = tk.Tk()

    app = WeightRecorderGUI(root)

    root.mainloop()


if __name__ == "__main__":

    main()
