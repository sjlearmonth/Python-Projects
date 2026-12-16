import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg
)
from weight_record import WeightRecord

class WeightRecorderGUI:

    def __init__(self, root):

        self.root = root

        self.root.title("Weight Recorder")
        self.root.geometry("400x500+50+100")
        self.root.minsize(400, 450)

        self.users = {

            "Stephen": WeightRecord("Stephen", 5, 7),
            "Corrina": WeightRecord("Corrina", 5, 3)

        }

        self.selected_user = tk.StringVar(
            value="Stephen"
        )

        self.weight_input = tk.StringVar()

        self.result = tk.StringVar(value="")
        
        self.create_widgets()

        self.create_graph_window()

        self.update_graph()

        self.root.bind_all("<KeyPress-q>", self.quit_application)

        self.root.bind_all("<KeyPress-Q>", self.quit_application)

    def quit_application(self, event=None):

        self.root.destroy()

    def create_widgets(self):

        main_frame = ttk.Frame(
            self.root,
            padding=20
        )

        main_frame.pack(
            fill="both",
            expand=True
        )

        ttk.Label(
            main_frame,
            text="Weight Loss Recorder",
            font=("Helvetica", 24, "bold")
        ).pack(pady=15)

        today = date.today()

        day = today.day

        if 11 <= day <= 13:

            suffix = "th"

        else:

            suffix = {
                1: "st",
                2: "nd",
                3: "rd"
            }.get(day % 10, "th")

        ttk.Label(
            main_frame,
            text=today.strftime(f"{day}{suffix} %B %Y")
        ).pack(pady=5)

        ttk.Label(
            main_frame,
            text="Select person:"
        ).pack(pady=5)

        style = ttk.Style()

        style = ttk.Style()

        style.map(
            "Person.TCombobox",
            fieldbackground=[("readonly", "black")],
            foreground=[("readonly", "white")],
            selectbackground=[("readonly", "black")],
            selectforeground=[("readonly", "white")]
        )

        self.user_selector = ttk.Combobox(
            main_frame,
            textvariable=self.selected_user,
            values=list(self.users.keys()),
            state="readonly",
            width=8,
            font=("Helvetica", 20),
            justify="center",
            style="Person.TCombobox"
        )

        self.user_selector.pack(pady=5)

        self.user_selector.bind(
            "<<ComboboxSelected>>",
            self.change_user
        )

        ttk.Label(
            main_frame,
            text="Enter weight in pounds:"
        ).pack(pady=5)

        self.weight_entry = ttk.Entry(
            main_frame,
            textvariable=self.weight_input,
            font=("Helvetica", 18),
            justify="center",
            width=10
        )

        self.weight_entry.pack(pady=5)

        self.weight_entry.bind(
            "<Return>",
            lambda event: self.record_weight()
        )

        button_frame = ttk.Frame(main_frame)

        button_frame.pack(pady=10)

        ttk.Button(
            button_frame,
            text="Record Weight",
            command=self.record_weight
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Clear",
            command=self.clear_input
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Show Graph",
            command=self.show_graph_window
        ).pack(side="left", padx=5)

        ttk.Label(
            main_frame,
            textvariable=self.result,
            font=("Helvetica", 14),
            justify="center"
        ).pack(pady=10)

        self.weight_entry.focus_set()

    def show_graph_window(self):

        self.graph_window.deiconify()

        self.graph_window.lift()

    def create_graph_window(self):

        self.graph_window = tk.Toplevel(self.root)

        self.graph_window.title("Weight History")

        self.graph_window.geometry("800x500+470+100")

        self.graph_window.minsize(500, 350)

        graph_frame = ttk.Frame(
            self.graph_window,
            padding=10
        )

        graph_frame.pack(
            fill="both",
            expand=True
        )

        self.figure = Figure(
            figsize=(8, 5),
            dpi=100
        )

        self.axes = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=graph_frame
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        self.graph_window.protocol(
            "WM_DELETE_WINDOW",
            self.graph_window.withdraw
        )

    def record_weight(self):

        user = self.users[
            self.selected_user.get()
        ]

        weight_str = self.weight_input.get()

        if not user.fetch_and_validate_weight(
            weight_str
        ):

            messagebox.showerror(
                "Invalid Weight",
                "Please enter a finite, positive weight."
            )

            return

        user.convert()

        confirmation = messagebox.askyesno(
            "Confirm Weight",
            f"Person: {user.name}\n\n"
            f"Weight: {user.weight_in_pounds} lbs\n"
            f"Weight: {user.stones}st "
            f"{user.pounds}lbs\n"
            f"BMI: {user.bmi:.2f}\n\n"
            "Is this weight correct?"
        )

        if not confirmation:

            return

        try:

            user.update_weight_and_bmi_record()

        except OSError as error:

            messagebox.showerror(
                "File Error",
                str(error)
            )

            return

        self.result.set(
            f"{user.name}'s weight: "
            f"{user.stones}st {user.pounds}lbs\n"
            f"{user.weight_in_kg:.2f} kg"
            f"     BMI: {user.bmi:.2f}\n"
            "Weight successfully recorded."
        )

        self.update_graph()

    def clear_input(self):

        self.weight_input.set("")

        self.result.set(
            "Enter a weight in pounds."
        )

        self.weight_entry.focus_set()

    def change_user(self, event=None):

        self.clear_input()

        self.update_graph()

    def update_graph(self):

        user = self.users[
            self.selected_user.get()
        ]

        dates = []
        weights = []

        sorted_history = sorted(
            user.weight_history.items(),
            key=lambda item: datetime.strptime(
                item[0],
                "%d-%m-%Y"
            )
        )

        for date_string, record in sorted_history:

            record_date = datetime.strptime(
                date_string,
                "%d-%m-%Y"
            )

            if "total_pounds" in record:

                weight = record["total_pounds"]

            else:

                weight = (
                    record["stones"] * 14
                    + record["pounds"]
                )

            dates.append(record_date)
            weights.append(weight)

        self.axes.clear()

        if dates:

            self.axes.plot(
                dates,
                weights,
                marker="o",
                linestyle="-",
                linewidth=2
            )

        else:

            self.axes.text(
                0.5,
                0.5,
                "No weight records available",
                transform=self.axes.transAxes,
                horizontalalignment="center"
            )

        self.axes.set_title(
            f"{user.name}'s Weight History"
        )

        self.axes.set_xlabel("Date")
        self.axes.set_ylabel("Weight (lbs)")

        self.axes.grid(
            True,
            alpha=0.3
        )

        self.figure.autofmt_xdate()
        self.figure.tight_layout()

        self.canvas.draw()
