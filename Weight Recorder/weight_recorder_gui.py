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

        self.create_widgets()

        self.create_graph_window()

        self.create_bmi_graph_window()

        self.update_graph()

        self.update_bmi_graph()

        self.root.bind_all("<KeyPress-q>", self.quit_application)

        self.root.bind_all("<KeyPress-Q>", self.quit_application)

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.quit_application
        )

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

        project_directory = (
                Path.home() / "Python Projects" / "Weight Recorder"
        )

        source_directory = (
                Path.home() / "Library" / "Application Support"
                / "Weight Recorder"
        )

        destination_directory = project_directory / "data"

        destination_directory.mkdir(
            parents=True,
            exist_ok=True
        )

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

        try:

            for filename in filenames:
                shutil.copy2(
                    source_directory / filename,
                    destination_directory / filename
                )

            subprocess.run(
                [git, "push", "origin", "main"],
                cwd=project_directory,
                env=git_environment,
                check=True,
                capture_output=True,
                text=True,
                timeout=60
            )

            result = subprocess.run(
                [
                    git, "diff", "--cached", "--quiet",
                    "--", "data/corrina.json", "data/stephen.json"
                ],
                cwd=project_directory
            )

            if result.returncode == 1:

                subprocess.run(
                    [
                        git,
                        "commit",
                        "-m",
                        f"Update weight records: {date.today():%d-%m-%Y}",
                        "--",
                        "data/corrina.json",
                        "data/stephen.json"
                    ],
                    cwd=project_directory,
                    check=True
                )

            elif result.returncode != 0:

                raise RuntimeError("Unable to check Git changes.")

            subprocess.run(
                [git, "push"],
                cwd=project_directory,
                check=True,
                timeout=60
            )

            return True

        except (OSError, subprocess.SubprocessError, RuntimeError) as error:

            messagebox.showerror(
                "GitHub Backup Failed",
                str(error)
            )

        except subprocess.CalledProcessError as error:

            messagebox.showerror(
                "GitHub Backup Failed",
                error.stderr or error.stdout or str(error)
            )

            return False

        except (OSError, subprocess.SubprocessError, RuntimeError) as error:

            messagebox.showerror(
                "GitHub Backup Failed",
                str(error)
            )

            return False

            return False

    def hide_bmi_graph_window(self):

        self.bmi_graph_window.withdraw()

        self.bmi_button.configure(text="Show BMI")

    def toggle_bmi_graph_window(self):

        if self.bmi_graph_window.state() == "withdrawn":

            self.bmi_graph_window.deiconify()

            self.bmi_graph_window.lift()

            self.bmi_button.configure(text="Hide BMI")

        else:

            self.hide_bmi_graph_window()

    def update_bmi_graph(self):

        VISIBLE_WEEKS = 10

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

        self.bmi_axes.clear()

        self.bmi_axes.set_facecolor("palegreen")

        self.bmi_figure.set_facecolor("honeydew")

        if number_of_weeks > 0:

            self.bmi_axes.plot(
                x,
                stephen_bmi,
                color="blue",
                marker="o",
                markersize=6,
                linewidth=2,
                label="Stephen"
            )

            self.bmi_axes.plot(
                x,
                corrina_bmi,
                color="hotpink",
                marker="o",
                markersize=6,
                linewidth=2,
                label="Corrina"
            )

            self.bmi_axes.legend()

        else:

            self.bmi_axes.text(
                0.5,
                0.5,
                "Waiting for both weights to be recorded",
                transform=self.bmi_axes.transAxes,
                horizontalalignment="center",
                verticalalignment="center"
            )

        self.bmi_axes.set_xticks(
            np.arange(
                start_week,
                start_week + VISIBLE_WEEKS
            )
        )

        self.bmi_axes.set_xticklabels(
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

        self.bmi_axes.set_xlim(
            start_week - 0.5,
            start_week + VISIBLE_WEEKS - 0.5
        )

        self.bmi_axes.set_title("Weekly BMI History")

        self.bmi_axes.set_xlabel("Week")

        self.bmi_axes.set_ylabel("BMI (kg/m²)")

        self.bmi_axes.grid(True, alpha=0.3)

        self.bmi_figure.tight_layout()

        self.bmi_canvas.draw()

    def create_bmi_graph_window(self):

        self.bmi_graph_window = tk.Toplevel(self.root)

        self.bmi_graph_window.title("BMI History")

        self.bmi_graph_window.geometry("600x250+590+440")

        self.bmi_graph_window.minsize(500, 150)

        bmi_frame = ttk.Frame(
            self.bmi_graph_window,
            padding=10
        )

        bmi_frame.pack(fill="both", expand=True)

        self.bmi_figure = Figure(
            figsize=(8, 5),
            dpi=100
        )

        self.bmi_axes = self.bmi_figure.add_subplot(111)

        self.bmi_canvas = FigureCanvasTkAgg(
            self.bmi_figure,
            master=bmi_frame
        )

        self.bmi_canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        self.bmi_graph_window.protocol(
            "WM_DELETE_WINDOW",
            self.hide_bmi_graph_window
        )

        self.bmi_graph_window.withdraw()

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

        # Second row: Weight Graph and BMI Graph

        self.graph_button = ttk.Button(
            button_frame,
            text="Hide Graph",
            command=self.toggle_graph_window
        )

        self.graph_button.grid(
            row=1,
            column=0,
            padx=5,
            pady=5,
            sticky="ew"
        )

        self.bmi_button = ttk.Button(
            button_frame,
            text="Show BMI",
            command=self.toggle_bmi_graph_window
        )

        self.bmi_button.grid(
            row=1,
            column=1,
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

    def toggle_graph_window(self):

        if self.graph_window.state() == "withdrawn":

            self.graph_window.deiconify()

            self.graph_window.lift()

            self.graph_button.configure(text="Hide Graph")

        else:

            self.graph_window.withdraw()

            self.graph_button.configure(text="Show Graph")

    def clear_default_weight(self, event=None):

        if self.weight_input.get() == "0.0":

            self.weight_input.set("")

    def show_graph_window(self):

        self.graph_window.deiconify()

        self.graph_window.lift()

    def create_graph_window(self):

        self.graph_window = tk.Toplevel(self.root)

        self.graph_window.title("Weight History")

        self.graph_window.geometry("600x325+590+75")

        self.graph_window.minsize(500, 150)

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

        self.graph_button.configure(text="Show Graph")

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

        self.update_bmi_graph()

    def clear_input(self):

        self.weight_input.set("0.0")

        self.result.set("")

        self.weight_entry.focus_set()

    def change_user(self, event=None):

        self.user_selector.selection_clear()

        self.clear_input()

        self.update_graph()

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

        if number_of_weeks > 0:

            x = np.arange(start_week, number_of_weeks)

            bar_width = 0.35

            self.axes.bar(
                x - bar_width / 2,
                stephen_weights,
                width=bar_width,
                color="blue",
                label="Stephen"
            )

            self.axes.bar(
                x + bar_width / 2,
                corrina_weights,
                width=bar_width,
                color="pink",
                label="Corrina"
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

        self.axes.set_ylim(bottom=0)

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