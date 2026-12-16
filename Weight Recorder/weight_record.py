import json
import math
from datetime import date
from pathlib import Path

class WeightRecord:

    POUNDS_PER_STONE = 14.0
    POUNDS_PER_KG = 2.20462262185
    METERS_PER_INCH = 0.0254
    INCHES_PER_FOOT = 12

    DATA_DIRECTORY = (
        Path.home()
        / "Library"
        / "Application Support"
        / "Weight Recorder"
    )

    def __init__(self, name: str,
                 height_feet: int,
                 height_inches: int):

        self.name = name

        self.weight_history: dict[
            str, dict[str, int | float]
        ] = {}

        self.DATA_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True
        )

        self.json_file = (
            self.DATA_DIRECTORY
            / f"{self.name.lower()}.json"
        )

        self.weight_in_pounds = None
        self.weight_is_valid = False
        self.stones = None
        self.pounds = None
        self.weight_in_kg = None
        self.bmi = None

        self.height_in_metres = (
            height_feet * self.INCHES_PER_FOOT
            + height_inches
        ) * self.METERS_PER_INCH

        try:

            with self.json_file.open("r") as file:

                self.weight_history = json.load(file)

        except FileNotFoundError:

            with self.json_file.open("w") as file:

                json.dump(
                    self.weight_history,
                    file,
                    indent=4
                )

    def fetch_and_validate_weight(self, weight_str: str):

        self.weight_is_valid = False
        self.weight_in_pounds = None

        try:

            weight = float(weight_str)

            if not math.isfinite(weight):

                return False

            if weight <= 0.0:

                return False

        except ValueError:

            return False

        self.weight_in_pounds = weight
        self.weight_is_valid = True

        return True

    def convert(self):

        if self.weight_in_pounds is not None:

            self.stones = int(
                self.weight_in_pounds
                / self.POUNDS_PER_STONE
            )

            self.pounds = round(
                self.weight_in_pounds
                % self.POUNDS_PER_STONE
            )

            if self.pounds == self.POUNDS_PER_STONE:

                self.stones += 1
                self.pounds = 0

            self.weight_in_kg = (
                self.weight_in_pounds
                / self.POUNDS_PER_KG
            )

            self.bmi = round(
                self.weight_in_kg
                / self.height_in_metres ** 2,
                2
            )

    def update_weight_and_bmi_record(self):

        if not self.weight_is_valid:

            raise ValueError("Invalid weight.")

        todays_date = date.today().strftime(
            "%d-%m-%Y"
        )

        self.convert()

        self.weight_history[todays_date] = {

            "stones": self.stones,
            "pounds": self.pounds,
            "BMI": self.bmi,
            "total_pounds": self.weight_in_pounds

        }

        with self.json_file.open("w") as file:

            json.dump(
                self.weight_history,
                file,
                indent=4
            )
