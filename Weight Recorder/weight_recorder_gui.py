import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import (FigureCanvasTkAgg)
from weight_record import WeightRecord
import numpy as np
import subprocess
import shutil
from pathlib import Path
import os
import mplcursors

class WeightRecorderGUI:

    def __init__(self, root):

        self.root = root

        self.root.title("Weight Recorder")
        self.root.geometry("520x500+50+100")
        self.root.minsize(400, 450)

        self.users = {

            "Stephen": WeightRecord("Stephen", 5, 7),
            "Corrina": WeightRecord("Corrina", 5, 3)

        }

        self.selected_user = tk.StringVar(
            value="Stephen"
        )

        self.weight_input = tk.StringVar(value="0.0")

        self.result = tk.StringVar(value="")

        self.current_graph = "weight"

        self.create_widgets()

        self.create_graph_window()

        self.refresh_graph()

        self.root.bind_all("<KeyPress-q>", self.quit_application)

        self.root.bind_all("<KeyPress-Q>", self.quit_application)

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.quit_application
        )

    @staticmethod
    def get_weight_change_text(current_weight, previous_weight):
        """
        Return a description of the weight change in pounds.
        """

        if previous_weight is None:
            return "First recorded weight"

        weight_change = round(
            current_weight - previous_weight, 2
        )

        if weight_change > 0:
            return f"Weight gain: {weight_change:.2f} lb"

        elif weight_change < 0:
            return f"Weight loss: {abs(weight_change):.2f} lb"

        else:
            return "No weight change"

    def backup_to_github(self):

        project_directory = (
                Path.home() / "Python Projects" / "Weight Recorder"
        )

        source_directory = (
                Path.home() / "Library" / "Application Support"
                / "Weight Recorder"
        )

        destination_directory = project_directory / "data"

        filenames = ["corrina.json", "stephen.json"]

        git = "/opt/homebrew/bin/git"

        git_environment = os.environ.copy()

        git_environment["PATH"] = (
            "/opt/homebrew/bin:"
            "/opt/homebrew/sbin:"
            "/usr/local/bin:"
            "/usr/bin:"
            "/bin:"
            "/usr/sbin:"
            "/sbin"
        )

        git_environment["GIT_TERMINAL_PROMPT"] = "0"

        def run_git(*arguments, check=True):

            return subprocess.run(
                [git, *arguments],
                cwd=project_directory,
                env=git_environment,
                check=check,
                capture_output=True,
                text=True,
                timeout=60
            )

        try:

            destination_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            # Check that the current branch is main.

            branch = run_git(
                "branch", "--show-current"
            ).stdout.strip()

            if branch != "main":
                raise RuntimeError(
                    f"Expected branch main, found {branch}."
                )

            # Copy the JSON files.

            for filename in filenames:
                shutil.copy2(
                    source_directory / filename,
                    destination_directory / filename
                )

            # Stage the updated JSON files.

            run_git(
                "add",
                "--",
                "data/corrina.json",
                "data/stephen.json"
            )

            # Check whether the JSON files have changed.

            result = run_git(
                "diff",
                "--cached",
                "--quiet",
                "--",
                "data/corrina.json",
                "data/stephen.json",
                check=False
            )

            # Commit the updated JSON files.

            if result.returncode == 1:

                run_git(
                    "commit",
                    "-m",
                    f"Update weight records: {date.today():%d-%m-%Y}",
                    "--",
                    "data/corrina.json",
                    "data/stephen.json"
                )

            elif result.returncode != 0:

                raise RuntimeError(
                    result.stderr or
                    "Unable to check Git changes."
                )

            # Upload the committed files to GitHub.

            run_git("push", "origin", "main")

            return True

        except subprocess.CalledProcessError as error:

            messagebox.showerror(
                "GitHub Backup Failed",
                error.stderr or error.stdout or str(error)
            )

            return False

        except (OSError, subprocess.SubprocessError,
                RuntimeError) as error:

            messagebox.showerror(
                "GitHub Backup Failed",
                str(error)
            )

            return False

    def update_bmi_graph(self):

        VISIBLE_WEEKS = 10

        HEALTHY_BMI_MIN = 18.5
        HEALTHY_BMI_MAX = 24.9

        stephen = self.users["Stephen"]
        corrina = self.users["Corrina"]

        stephen_history = sorted(
            stephen.weight_history.items(),
            key=lambda item: datetime.strptime(
                item[0], "%d-%m-%Y"
            )
        )

        corrina_history = sorted(
            corrina.weight_history.items(),
            key=lambda item: datetime.strptime(
                item[0], "%d-%m-%Y"
            )
        )

        number_of_weeks = min(
            len(stephen_history),
            len(corrina_history)
        )

        start_week = max(
            0,
            number_of_weeks - VISIBLE_WEEKS
        )

        stephen_bmi = []
        corrina_bmi = []

        for week in range(start_week, number_of_weeks):

            stephen_bmi.append(
                stephen_history[week][1]["BMI"]
            )

            corrina_bmi.append(
                corrina_history[week][1]["BMI"]
            )

        x = np.arange(start_week, number_of_weeks)

        self.axes.clear()

        self.axes.set_facecolor("white")

        self.figure.set_facecolor("honeydew")

        # Shade the entire healthy BMI region.

        self.axes.axhspan(
            HEALTHY_BMI_MIN,
            HEALTHY_BMI_MAX,
            facecolor="lightgreen",
            alpha=0.5,
            label="Healthy BMI range",
            zorder=0
        )

        # Lower healthy BMI boundary.

        self.axes.axhline(
            y=HEALTHY_BMI_MIN,
            color="darkgreen",
            linestyle="--",
            linewidth=1.5
        )

        # Upper healthy BMI boundary.

        self.axes.axhline(
            y=HEALTHY_BMI_MAX,
            color="darkgreen",
            linestyle="--",
            linewidth=1.5
        )

        # Plot the recorded BMI values.

        if number_of_weeks > 0:

            self.axes.plot(
                x,
                stephen_bmi,
                color="blue",
                marker="o",
                markersize=6,
                linewidth=2,
                label="Stephen",
                zorder=3
            )

            self.axes.plot(
                x,
                corrina_bmi,
                color="hotpink",
                marker="o",
                markersize=6,
                linewidth=2,
                label="Corrina",
                zorder=3
            )

        else:

            self.axes.text(
                0.5,
                0.5,
                "Waiting for both weights to be recorded",
                transform=self.axes.transAxes,
                horizontalalignment="center",
                verticalalignment="center"
            )

        self.axes.legend(
            loc="upper right",
            fontsize=8
        )

        # Configure the horizontal axis.

        self.axes.set_xticks(
            np.arange(
                start_week,
                start_week + VISIBLE_WEEKS
            )
        )

        self.axes.set_xticklabels(
            [
                f"Week {week + 1}"
                for week in range(
                    start_week,
                    start_week + VISIBLE_WEEKS
                )
            ],
            rotation=45,
            ha="right"
        )

        self.axes.set_xlim(
            start_week - 0.5,
            start_week + VISIBLE_WEEKS - 0.5
        )

        # Configure the vertical axis.

        self.axes.set_ylim(
            bottom=17.0
        )

        self.axes.set_title("Weekly BMI History")

        self.axes.set_xlabel("Week")

        self.axes.set_ylabel("BMI (kg/m²)")

        self.axes.set_axisbelow(True)

        self.axes.grid(True, alpha=0.3)

        self.figure.tight_layout()

        self.canvas.draw()

    def quit_application(self, event=None):

        if self.backup_to_github():
            self.root.destroy()

    def create_widgets(self):

        main_frame = ttk.Frame(self.root, padding=20)

        main_frame.pack(fill="both", expand=True)

        # Application title

        ttk.Label(
            main_frame,
            text="Weight Loss Recorder",
            font=("Helvetica", 24, "bold")
        ).pack(pady=15)

        # Display today's date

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
            text=today.strftime(f"{day}{suffix} %B %Y"),
            font=("Helvetica", 16, "bold")
        ).pack(pady=5)

        # Person selection

        ttk.Label(
            main_frame,
            text="Select person:"
        ).pack(pady=5)

        self.user_selector = ttk.Combobox(
            main_frame,
            textvariable=self.selected_user,
            values=list(self.users.keys()),
            state="readonly",
            width=8,
            font=("Helvetica", 20),
            justify="center"
        )

        self.user_selector.pack(pady=5)

        self.user_selector.bind(
            "<<ComboboxSelected>>",
            self.change_user
        )

        # Weight input

        ttk.Label(
            main_frame,
            text="Enter weight in pounds:"
        ).pack(pady=5)

        self.weight_entry = ttk.Entry(
            main_frame,
            textvariable=self.weight_input,
            font=("Helvetica", 18),
            justify="center",
            width=20
        )

        self.weight_entry.pack(pady=5)

        self.weight_entry.bind(
            "<Button-1>",
            self.clear_default_weight
        )

        self.weight_entry.bind(
            "<Return>",
            lambda event: self.record_weight()
        )

        # Button frame

        button_frame = ttk.Frame(main_frame)

        button_frame.pack(pady=10)

        # First row: Record Weight and Clear

        ttk.Button(
            button_frame,
            text="Record Weight",
            command=self.record_weight
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=5,
            sticky="ew"
        )

        ttk.Button(
            button_frame,
            text="Clear",
            command=self.clear_input
        ).grid(
            row=0,
            column=1,
            padx=5,
            pady=5,
            sticky="ew"
        )

        # Second row: toggle the shared graph window

        self.graph_button = ttk.Button(
            button_frame,
            text="Show BMI Chart",
            command=self.toggle_graph
        )

        self.graph_button.grid(
            row=1,
            column=0,
            columnspan=2,
            padx=5,
            pady=5,
            sticky="ew"
        )

        # Make both button columns equal in width

        button_frame.columnconfigure(
            0, weight=1, uniform="buttons"
        )

        button_frame.columnconfigure(
            1, weight=1, uniform="buttons"
        )

        # Display weight and BMI results

        ttk.Label(
            main_frame,
            textvariable=self.result,
            font=("Helvetica", 14),
            justify="center"
        ).pack(pady=10)

        # Set keyboard focus

        self.weight_entry.focus_set()

    def clear_default_weight(self, event=None):

        if self.weight_input.get() == "0.0":

            self.weight_input.set("")

    def create_graph_window(self):

        self.graph_window = tk.Toplevel(self.root)

        self.graph_window.title("Weight History")

        self.root.update_idletasks()
        graph_x = self.root.winfo_x() + self.root.winfo_width() + 20
        graph_y = self.root.winfo_y()
        available_width = self.root.winfo_screenwidth() - graph_x - 20
        graph_width = max(300, min(700, available_width))

        self.graph_window.geometry(
            f"{graph_width}x450+{graph_x}+{graph_y}"
        )
        self.graph_window.minsize(300, 250)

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
            self.hide_graph_window
        )

    def hide_graph_window(self):

        self.graph_window.withdraw()
        self.graph_button.configure(
            text="Show Weight Graph" if self.current_graph == "weight"
            else "Show BMI Chart"
        )

    def toggle_graph(self):

        # If the window was closed, reopen the current chart first.
        if self.graph_window.state() != "withdrawn":
            self.current_graph = (
                "bmi" if self.current_graph == "weight" else "weight"
            )

        self.graph_window.deiconify()
        self.refresh_graph()
        self.graph_window.lift()

    def refresh_graph(self):

        if getattr(self, "weight_cursor", None) is not None:
            self.weight_cursor.remove()
            self.weight_cursor = None

        if self.current_graph == "weight":
            self.graph_window.title("Weight History")
            self.graph_button.configure(text="Show BMI Chart")
            self.update_graph()
        else:
            self.graph_window.title("BMI History")
            self.graph_button.configure(text="Show Weight Graph")
            self.update_bmi_graph()

        if self.graph_window.state() == "withdrawn":
            self.graph_button.configure(
                text="Show Weight Graph" if self.current_graph == "weight"
                else "Show BMI Chart"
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

        self.refresh_graph()

    def clear_input(self):

        self.weight_input.set("0.0")

        self.result.set("")

        self.weight_entry.focus_set()

    def change_user(self, event=None):

        self.user_selector.selection_clear()

        self.clear_input()

        self.refresh_graph()

    def update_graph(self):

        stephen = self.users["Stephen"]
        corrina = self.users["Corrina"]

        stephen_history = sorted(
            stephen.weight_history.items(),
            key=lambda item: datetime.strptime(
                item[0], "%d-%m-%Y"
            )
        )

        corrina_history = sorted(
            corrina.weight_history.items(),
            key=lambda item: datetime.strptime(
                item[0], "%d-%m-%Y"
            )
        )

        number_of_weeks = min(
            len(stephen_history),
            len(corrina_history)
        )

        VISIBLE_WEEKS = 10

        start_week = max(0, number_of_weeks - VISIBLE_WEEKS)

        stephen_weights = []
        corrina_weights = []

        for week in range(start_week, number_of_weeks):
            stephen_record = stephen_history[week][1]
            corrina_record = corrina_history[week][1]

            stephen_weights.append(
                stephen_record.get(
                    "total_pounds",
                    stephen_record["stones"] * 14
                    + stephen_record["pounds"]
                )
            )

            corrina_weights.append(
                corrina_record.get(
                    "total_pounds",
                    corrina_record["stones"] * 14
                    + corrina_record["pounds"]
                )
            )

        self.axes.clear()

        self.axes.set_facecolor("green")

        self.figure.set_facecolor("white")

        if number_of_weeks > 0:

            x = np.arange(start_week, number_of_weeks)

            bar_width = 0.35

            stephen_bars = self.axes.bar(
                x - bar_width / 2,
                stephen_weights,
                width=bar_width,
                color="blue",
                label="Stephen"
            )

            corrina_bars = self.axes.bar(
                x + bar_width / 2,
                corrina_weights,
                width=bar_width,
                color="pink",
                label="Corrina"
            )

            # Display a temporary annotation while hovering over a bar.
            self.weight_cursor = mplcursors.cursor(
                [stephen_bars, corrina_bars],
                hover=mplcursors.HoverMode.Transient
            )

            @self.weight_cursor.connect("add")
            def on_hover(sel):

                index = int(sel.index)
                week = start_week + index

                if sel.artist is stephen_bars:
                    name = "Stephen"
                    history = stephen_history
                    weights = stephen_weights
                elif sel.artist is corrina_bars:
                    name = "Corrina"
                    history = corrina_history
                    weights = corrina_weights
                else:
                    return

                current_weight = weights[index]
                previous_weight = None

                if week > 0:
                    record = history[week - 1][1]
                    previous_weight = record.get("total_pounds")
                    if previous_weight is None:
                        previous_weight = record["stones"] * 14 + record["pounds"]

                change_text = self.get_weight_change_text(
                    current_weight, previous_weight
                )

                previous_text = (
                    f"Previous: {previous_weight:.2f} lb\n"
                    if previous_weight is not None else ""
                )

                sel.annotation.set_text(
                    f"{name} — {history[week][0]}\n"
                    f"Weight: {current_weight:.2f} lb\n"
                    f"{previous_text}{change_text}"
                )
                sel.annotation.set_color("black")
                sel.annotation.get_bbox_patch().set(
                    facecolor="lightyellow",
                    edgecolor="grey",
                    alpha=0.95
                )

            self.axes.set_xticks(
                np.arange(start_week, start_week + VISIBLE_WEEKS)
            )

            self.axes.set_xticklabels(
                [
                    f"Week {week + 1}"
                    for week in range(
                    start_week,
                    start_week + VISIBLE_WEEKS
                )
                ],
                rotation=45,
                ha="right"
            )

            self.axes.legend()

        else:

            self.axes.text(
                0.5,
                0.5,
                "Waiting for both weights to be recorded",
                transform=self.axes.transAxes,
                horizontalalignment="center",
                verticalalignment="center"
            )

        self.axes.set_title("Weekly Weight History")

        self.axes.set_xlabel("Week")

        self.axes.set_ylabel("Weight (lbs)")

        self.axes.set_ylim(bottom=200)

        self.axes.set_axisbelow(True)

        self.axes.grid(
            axis="y",
            alpha=0.3
        )

        self.figure.tight_layout()

        self.axes.set_xlim(
            start_week - 0.5,
            start_week + VISIBLE_WEEKS - 0.5
        )

        self.canvas.draw()