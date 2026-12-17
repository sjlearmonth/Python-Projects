import csv
import requests

from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo


SHELLY_IP = "192.168.0.21"

CSV_URL = f"http://{SHELLY_IP}/emeter/0/em_data.csv"

CSV_FILE = Path(__file__).resolve().parent / "em_data.csv"

OFF_PEAK_TARIFF = 0.09
PEAK_TARIFF = 0.33

OFF_PEAK_END = time(5, 0)

UTC_TIMEZONE = ZoneInfo("UTC")
UK_TIMEZONE = ZoneInfo("Europe/London")


def download_energy_data():

    response = requests.get(CSV_URL, timeout=120)

    response.raise_for_status()

    if not response.text.startswith("Date/time UTC,"):

        raise RuntimeError(
            f"Invalid CSV response: {response.text[:200]}"
        )

    CSV_FILE.write_bytes(response.content)

    print("Energy data downloaded successfully.")


def calculate_energy_cost(target_date):

    off_peak_energy_wh = 0.0
    peak_energy_wh = 0.0

    off_peak_samples = 0
    peak_samples = 0

    with open(CSV_FILE, "r", newline="") as file:

        reader = csv.DictReader(file)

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

    off_peak_energy_kwh = off_peak_energy_wh / 1000.0

    peak_energy_kwh = peak_energy_wh / 1000.0

    off_peak_cost = off_peak_energy_kwh * OFF_PEAK_TARIFF

    peak_cost = peak_energy_kwh * PEAK_TARIFF

    total_energy_kwh = (
        off_peak_energy_kwh + peak_energy_kwh
    )

    total_cost = off_peak_cost + peak_cost

    print("\n" + "=" * 55)

    print("DAILY ELECTRICITY CONSUMPTION AND COST")

    print(f"Date: {target_date:%d-%m-%Y}")

    print("=" * 55)

    print("\nOFF-PEAK PERIOD: 00:00 - 05:00")

    print(f"Tariff: £{OFF_PEAK_TARIFF:.2f}/kWh")

    print(f"Samples: {off_peak_samples}")

    print(f"Energy: {off_peak_energy_kwh:.4f} kWh")

    print(f"Cost: £{off_peak_cost:.4f}")

    print("\nPEAK PERIOD: 05:00 - 00:00")

    print(f"Tariff: £{PEAK_TARIFF:.2f}/kWh")

    print(f"Samples: {peak_samples}")

    print(f"Energy: {peak_energy_kwh:.4f} kWh")

    print(f"Cost: £{peak_cost:.4f}")

    print("\nTOTAL DAILY CONSUMPTION")

    print(f"Energy: {total_energy_kwh:.4f} kWh")

    print(f"Cost: £{total_cost:.2f}")

    print("=" * 55)

    if off_peak_samples + peak_samples == 0:

        print("WARNING: No measurements for this date.")


if __name__ == "__main__":

    try:

        download_energy_data()

        todays_date = datetime.now(UK_TIMEZONE).date()

        calculate_energy_cost(todays_date)

    except (requests.exceptions.RequestException,
            RuntimeError, OSError, ValueError) as error:

        print(f"Error: {error}")