
import tkinter as tk
from tkinter import ttk
import csv
import io
import requests
import threading

from queue import Queue, Empty
from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


# ====================================================
# Configuration
# ====================================================

SHELLY_IP = "192.168.0.21"

CSV_URL = f"http://{SHELLY_IP}/emeter/0/em_data.csv"

CSV_FILE = Path(__file__).resolve().parent / "em_data.csv"

OFF_PEAK_TARIFF = 0.09
PEAK_TARIFF = 0.33

OFF_PEAK_END = time(5, 0)

UTC_TIMEZONE = ZoneInfo("UTC")
UK_TIMEZONE = ZoneInfo("Europe/London")


# ====================================================
# Colours
# ====================================================

BACKGROUND = "#EDF2F7"
DARK_BLUE = "#19334B"
WHITE = "#FFFFFF"

GREEN_BACKGROUND = "#E0F3E7"
GREEN_TEXT = "#17613D"
GREEN_BAR = "#27865D"

ORANGE_BACKGROUND = "#FFF0D7"
ORANGE_TEXT = "#995B13"
ORANGE_BAR = "#D49A35"

BLUE = "#2563EB"
LIGHT_GREEN = "#8AEFB4"


# ====================================================
# Download historical energy data
# ====================================================

def download_energy_data():

    response = requests.get(
        CSV_URL,
        timeout=120
    )

    response.raise_for_status()

    if not response.text.startswith("Date/time UTC,"):

        raise RuntimeError(
            f"Invalid CSV response: {response.text[:200]}"
        )

    CSV_FILE.write_bytes(response.content)

    return response.text


# ====================================================
# Calculate electricity consumption and cost
# ====================================================

def calculate_energy_cost(csv_data, target_date):

    off_peak_energy_wh = 0.0
    peak_energy_wh = 0.0

    off_peak_samples = 0
    peak_samples = 0

    reader = csv.DictReader(io.StringIO(csv_data))

    for row in reader:

        timestamp = datetime.strptime(
            row["Date/time UTC"],
            "%Y-%m-%d %H:%M"
        )

        timestamp = timestamp.replace(
            tzinfo=UTC_TIMEZONE
        )

        timestamp = timestamp.astimezone(
            UK_TIMEZONE
        )

        if timestamp.date() != target_date:
            continue

        energy_wh = float(
            row["Active energy Wh (1)"]
        )

        if timestamp.time() < OFF_PEAK_END:

            off_peak_energy_wh += energy_wh

            off_peak_samples += 1

        else:

            peak_energy_wh += energy_wh

            peak_samples += 1

    off_peak_kwh = off_peak_energy_wh / 1000.0

    peak_kwh = peak_energy_wh / 1000.0

    off_peak_cost = off_peak_kwh * OFF_PEAK_TARIFF

    peak_cost = peak_kwh * PEAK_TARIFF

    return {
        "off_peak_kwh": off_peak_kwh,
        "peak_kwh": peak_kwh,
        "off_peak_cost": off_peak_cost,
        "peak_cost": peak_cost,
        "total_kwh": off_peak_kwh + peak_kwh,
        "total_cost": off_peak_cost + peak_cost,
        "off_peak_samples": off_peak_samples,
        "peak_samples": peak_samples
    }


# ====================================================
# Graphical user interface
# ====================================================

class EnergyMonitorGUI:

    def __init__(self, root):

        self.root = root

        self.root.title("Shelly EM Monitor")

        self.root.geometry("700x780")

        self.root.minsize(600, 740)

        self.root.configure(bg=BACKGROUND)

        self.results_queue = Queue()

        self.csv_data = None

        self.selected_date = datetime.now(
            UK_TIMEZONE
        ).date()

        self.date_var = tk.StringVar(
            value=self.selected_date.strftime("%d-%m-%Y")
        )

        self.status_var = tk.StringVar(
            value="Waiting for energy data..."
        )

        self.off_peak_energy_var = tk.StringVar(
            value="— kWh"
        )

        self.off_peak_cost_var = tk.StringVar(
            value="£—"
        )

        self.peak_energy_var = tk.StringVar(
            value="— kWh"
        )

        self.peak_cost_var = tk.StringVar(
            value="£—"
        )

        self.total_energy_var = tk.StringVar(
            value="— kWh"
        )

        self.total_cost_var = tk.StringVar(
            value="£—"
        )

        self.off_peak_samples_var = tk.StringVar(
            value="Samples: —"
        )

        self.peak_samples_var = tk.StringVar(
            value="Samples: —"
        )

        self.create_widgets()

        self.root.after(100, self.check_queue)

        self.root.after(300, self.refresh_data)

        self.root.bind(
            "<KeyPress-q>",
            lambda event: self.root.destroy()
        )

    # ================================================
    # Create graphical interface
    # ================================================

    def create_widgets(self):

        main_frame = tk.Frame(
            self.root,
            bg=BACKGROUND
        )

        main_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        # Header

        header = tk.Frame(
            main_frame,
            bg=DARK_BLUE
        )

        header.pack(fill="x", pady=(0, 15))

        tk.Label(
            header,
            text="ELECTRICITY MONITOR",
            font=("Helvetica", 24, "bold"),
            bg=DARK_BLUE,
            fg=WHITE
        ).pack(pady=(18, 5))

        tk.Label(
            header,
            text="Shelly EM • Daily energy expenditure",
            font=("Helvetica", 13),
            bg=DARK_BLUE,
            fg="#CBD5E1"
        ).pack(pady=(0, 18))

        # Date selection

        date_frame = tk.Frame(
            main_frame,
            bg=BACKGROUND
        )

        date_frame.pack(fill="x", pady=(0, 15))

        ttk.Button(
            date_frame,
            text="◀",
            width=4,
            command=lambda: self.change_date(-1)
        ).pack(side="left")

        tk.Label(
            date_frame,
            textvariable=self.date_var,
            font=("Helvetica", 18, "bold"),
            bg=BACKGROUND,
            fg=DARK_BLUE
        ).pack(side="left", padx=12)

        ttk.Button(
            date_frame,
            text="▶",
            width=4,
            command=lambda: self.change_date(1)
        ).pack(side="left")

        ttk.Button(
            date_frame,
            text="Today",
            command=self.select_today
        ).pack(side="left", padx=8)

        self.refresh_button = ttk.Button(
            date_frame,
            text="Refresh Data",
            command=self.refresh_data
        )

        self.refresh_button.pack(side="right")

        # Off-peak and peak cards

        tariff_frame = tk.Frame(
            main_frame,
            bg=BACKGROUND
        )

        tariff_frame.pack(fill="x")

        tariff_frame.columnconfigure(0, weight=1)
        tariff_frame.columnconfigure(1, weight=1)

        off_peak_card = self.create_tariff_card(
            tariff_frame,
            "OFF-PEAK",
            "00:00 – 05:00",
            OFF_PEAK_TARIFF,
            self.off_peak_energy_var,
            self.off_peak_cost_var,
            self.off_peak_samples_var,
            GREEN_BACKGROUND,
            GREEN_TEXT
        )

        off_peak_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 6)
        )

        peak_card = self.create_tariff_card(
            tariff_frame,
            "PEAK",
            "05:00 – 00:00",
            PEAK_TARIFF,
            self.peak_energy_var,
            self.peak_cost_var,
            self.peak_samples_var,
            ORANGE_BACKGROUND,
            ORANGE_TEXT
        )

        peak_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(6, 0)
        )

        # Total consumption and cost

        total_frame = tk.Frame(
            main_frame,
            bg=DARK_BLUE
        )

        total_frame.pack(fill="x", pady=15)

        tk.Label(
            total_frame,
            text="TOTAL ELECTRICITY CONSUMPTION",
            font=("Helvetica", 13, "bold"),
            bg=DARK_BLUE,
            fg="#CBD5E1"
        ).pack(pady=(15, 4))

        tk.Label(
            total_frame,
            textvariable=self.total_energy_var,
            font=("Helvetica", 30, "bold"),
            bg=DARK_BLUE,
            fg=WHITE
        ).pack()

        tk.Label(
            total_frame,
            text="TOTAL ELECTRICITY COST",
            font=("Helvetica", 13, "bold"),
            bg=DARK_BLUE,
            fg="#CBD5E1"
        ).pack(pady=(12, 4))

        tk.Label(
            total_frame,
            textvariable=self.total_cost_var,
            font=("Helvetica", 42, "bold"),
            bg=DARK_BLUE,
            fg=LIGHT_GREEN
        ).pack(pady=(0, 15))

        # Energy consumption bar

        chart_frame = tk.Frame(
            main_frame,
            bg=WHITE
        )

        chart_frame.pack(fill="x")

        tk.Label(
            chart_frame,
            text="Energy consumption breakdown",
            font=("Helvetica", 14, "bold"),
            bg=WHITE,
            fg=DARK_BLUE
        ).pack(pady=(12, 5))

        self.chart = tk.Canvas(
            chart_frame,
            height=55,
            bg=WHITE,
            highlightthickness=0
        )

        self.chart.pack(fill="x", padx=15)

        legend_frame = tk.Frame(
            chart_frame,
            bg=WHITE
        )

        legend_frame.pack(fill="x", padx=15)

        tk.Label(
            legend_frame,
            text="● Off-peak",
            bg=WHITE,
            fg=GREEN_TEXT,
            font=("Helvetica", 12)
        ).pack(side="left")

        tk.Label(
            legend_frame,
            text="● Peak",
            bg=WHITE,
            fg=ORANGE_TEXT,
            font=("Helvetica", 12)
        ).pack(side="right")

        # Status message

        tk.Label(
            main_frame,
            textvariable=self.status_var,
            font=("Helvetica", 11),
            bg=BACKGROUND,
            fg=DARK_BLUE,
            wraplength=600
        ).pack(pady=(12, 5))

        ttk.Button(
            main_frame,
            text="Quit",
            command=self.root.destroy
        ).pack(pady=5)

    # ================================================
    # Create individual tariff cards
    # ================================================

    def create_tariff_card(
            self,
            parent,
            title,
            period,
            tariff,
            energy_var,
            cost_var,
            samples_var,
            background,
            foreground):

        frame = tk.Frame(
            parent,
            bg=background
        )

        tk.Label(
            frame,
            text=title,
            font=("Helvetica", 19, "bold"),
            bg=background,
            fg=foreground
        ).pack(pady=(15, 4))

        tk.Label(
            frame,
            text=period,
            font=("Helvetica", 13),
            bg=background,
            fg=foreground
        ).pack()

        tk.Label(
            frame,
            text=f"£{tariff:.2f}/kWh",
            font=("Helvetica", 13),
            bg=background,
            fg=foreground
        ).pack(pady=5)

        tk.Label(
            frame,
            textvariable=energy_var,
            font=("Helvetica", 25, "bold"),
            bg=background,
            fg=foreground
        ).pack(pady=(10, 3))

        tk.Label(
            frame,
            textvariable=cost_var,
            font=("Helvetica", 34, "bold"),
            bg=background,
            fg=foreground
        ).pack()

        tk.Label(
            frame,
            textvariable=samples_var,
            font=("Helvetica", 11),
            bg=background,
            fg=foreground
        ).pack(pady=(5, 15))

        return frame

    # ================================================
    # Change selected date
    # ================================================

    def change_date(self, days):

        new_date = self.selected_date + timedelta(
            days=days
        )

        today = datetime.now(UK_TIMEZONE).date()

        if new_date > today:
            return

        self.selected_date = new_date

        self.date_var.set(
            self.selected_date.strftime("%d-%m-%Y")
        )

        self.update_display()

    def select_today(self):

        self.selected_date = datetime.now(
            UK_TIMEZONE
        ).date()

        self.date_var.set(
            self.selected_date.strftime("%d-%m-%Y")
        )

        self.update_display()

    # ================================================
    # Download data using a background thread
    # ================================================

    def refresh_data(self):

        self.refresh_button.configure(state="disabled")

        self.status_var.set(
            "Downloading historical energy data..."
        )

        threading.Thread(
            target=self.download_worker,
            daemon=True
        ).start()

    def download_worker(self):

        try:

            csv_data = download_energy_data()

            self.results_queue.put(
                ("success", csv_data)
            )

        except Exception as error:

            self.results_queue.put(
                ("error", str(error))
            )

    # ================================================
    # Receive background thread results
    # ================================================

    def check_queue(self):

        try:

            result, data = self.results_queue.get_nowait()

            self.refresh_button.configure(
                state="normal"
            )

            if result == "success":

                self.csv_data = data

                self.update_display()

            else:

                self.status_var.set(
                    f"Download failed: {data}"
                )

        except Empty:

            pass

        self.root.after(100, self.check_queue)

    # ================================================
    # Update graphical measurements
    # ================================================

    def update_display(self):

        if self.csv_data is None:
            return

        try:

            results = calculate_energy_cost(
                self.csv_data,
                self.selected_date
            )

            sample_count = (
                results["off_peak_samples"]
                + results["peak_samples"]
            )

            if sample_count == 0:

                self.off_peak_energy_var.set("— kWh")
                self.off_peak_cost_var.set("£—")

                self.peak_energy_var.set("— kWh")
                self.peak_cost_var.set("£—")

                self.total_energy_var.set("— kWh")
                self.total_cost_var.set("£—")

                self.off_peak_samples_var.set("Samples: 0")
                self.peak_samples_var.set("Samples: 0")

                self.chart.delete("all")

                self.status_var.set(
                    "No historical data available for this date."
                )

                return

            self.off_peak_energy_var.set(
                f"{results['off_peak_kwh']:.3f} kWh"
            )

            self.off_peak_cost_var.set(
                f"£{results['off_peak_cost']:.2f}"
            )

            self.peak_energy_var.set(
                f"{results['peak_kwh']:.3f} kWh"
            )

            self.peak_cost_var.set(
                f"£{results['peak_cost']:.2f}"
            )

            self.total_energy_var.set(
                f"{results['total_kwh']:.3f} kWh"
            )

            self.total_cost_var.set(
                f"£{results['total_cost']:.2f}"
            )

            self.off_peak_samples_var.set(
                f"Samples: {results['off_peak_samples']}"
            )

            self.peak_samples_var.set(
                f"Samples: {results['peak_samples']}"
            )

            self.draw_energy_chart(
                results["off_peak_kwh"],
                results["peak_kwh"]
            )

            self.status_var.set(
                f"Available data: {sample_count} minute records"
                " • Standing charge excluded"
            )

        except Exception as error:

            self.status_var.set(
                f"Calculation error: {error}"
            )

    # ================================================
    # Draw energy consumption breakdown
    # ================================================

    def draw_energy_chart(self, off_peak, peak):

        self.chart.delete("all")

        total = off_peak + peak

        if total <= 0:
            return

        self.chart.update_idletasks()

        width = self.chart.winfo_width()

        off_peak_fraction = off_peak / total

        peak_fraction = peak / total

        split = width * off_peak_fraction

        self.chart.create_rectangle(
            0, 10, split, 42,
            fill=GREEN_BAR,
            outline=""
        )

        self.chart.create_rectangle(
            split, 10, width, 42,
            fill=ORANGE_BAR,
            outline=""
        )

        if off_peak_fraction > 0.10:

            self.chart.create_text(
                split / 2,
                26,
                text=f"{off_peak_fraction * 100:.1f}%",
                fill=WHITE,
                font=("Helvetica", 12, "bold")
            )

        if peak_fraction > 0.10:

            self.chart.create_text(
                (split + width) / 2,
                26,
                text=f"{peak_fraction * 100:.1f}%",
                fill=WHITE,
                font=("Helvetica", 12, "bold")
            )


# ====================================================
# Main program
# ====================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = EnergyMonitorGUI(root)

    root.mainloop()
