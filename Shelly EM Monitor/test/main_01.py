import requests
from pathlib import Path

SHELLY_IP = "192.168.0.21"

CSV_URL = f"http://{SHELLY_IP}/emeter/0/em_data.csv"

CSV_FILE = Path(__file__).resolve().parent / "em_data.csv"

def download_energy_data():

    try:

        response = requests.get(CSV_URL, timeout=60)

        response.raise_for_status()

        CSV_FILE.write_bytes(response.content)

        print("CSV file downloaded successfully.")

        print(f"File location: {CSV_FILE}")

        print(f"File size: {CSV_FILE.stat().st_size} bytes")

    except requests.exceptions.RequestException as error:

        print(f"Download failed: {error}")

    except OSError as error:

        print(f"Unable to save file: {error}")


if __name__ == "__main__":

    download_energy_data()