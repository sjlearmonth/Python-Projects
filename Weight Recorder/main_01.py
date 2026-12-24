import matplotlib.pyplot as plt
from datetime import date, timedelta
import json
from pathlib import Path
import math

class WeightRecord:

    POUNDS_PER_STONE = 14.0

    POUNDS_PER_KG = 2.20462262185

    METERS_PER_INCH = 0.0254

    INCHES_PER_FOOT = 12

    HEIGHT_STEPHEN = (5 * INCHES_PER_FOOT + 7) * METERS_PER_INCH

    HEIGHT_CORRINA = (5 * INCHES_PER_FOOT + 3) * METERS_PER_INCH

    def __init__(self, name: str, height_feet: int, height_inches):

        self.name = name

        self.weight_history: dict[str, dict[str, int | float]] = {}

        self.json_file: Path = Path(f"{self.name.lower()}.json")
        print(self.json_file)

        self.weight_in_pounds = None

        self.weight_is_valid = False

        self.stones = None

        self.pounds = None

        self.height_in_metres = (( height_feet * self.INCHES_PER_FOOT + height_inches ) *
                         self.METERS_PER_INCH)

        self.weight_in_kg = None

        try:

            with self.json_file.open("r") as file:

                self.weight_history = json.load(file)

        except FileNotFoundError:

            with self.json_file.open("w") as file:

                json.dump(self.weight_history, file, indent=4)

    def fetch_and_validate_weight(self):

        class InvalidWeightError(Exception):

            pass

        is_valid = False

        print()
        weight_str = input(f"Please enter {self.name}'s weight in pounds: ")

        # Check that the weight input is a float
        try:

            self.weight_in_pounds = float(weight_str)

            if not math.isfinite(self.weight_in_pounds):

                raise ValueError

            if self.weight_in_pounds <= 0.0:

                raise InvalidWeightError

        except ValueError:

            print("Error: You have not entered a valid weight.")
            print("Try again.")

        except InvalidWeightError:

            print("Error: You have entered a weight less than or equal to zero.")
            print("Try again.")

        else:

            is_valid = True

        return is_valid

    def convert(self):

        if self.weight_in_pounds is not None:

            self.stones = int(self.weight_in_pounds / self.POUNDS_PER_STONE)

            self.pounds = round(self.weight_in_pounds % self.POUNDS_PER_STONE)

            if self.pounds == self.POUNDS_PER_STONE:

                self.stones += 1

                self.pounds = 0

            else:

                pass

        else:

            pass

        return

    def update_user_weight(self):
        """
        This function updates the weight record of a given user.

        It prompts for a weight in pounds and checks that it is a valid float greater than zero.

        If it is valid, it then verifies that the correct weight has been entered, giving the user
        the opportunity to enter a new weight in pounds again.
        """

        self.weight_is_valid = self.fetch_and_validate_weight( )

        weight_is_not_valid = not self.weight_is_valid

        user_weight_not_verified = True

        while weight_is_not_valid or user_weight_not_verified:

            if weight_is_not_valid:

                self.weight_is_valid = self.fetch_and_validate_weight( )

                weight_is_not_valid = not self.weight_is_valid

            else:

                weight_is_verified = self.verify_weight( )

                if weight_is_verified == "Y" or weight_is_verified == "y":

                    user_weight_not_verified = False

                elif weight_is_verified == "N" or weight_is_verified == "n":

                    weight_is_not_valid = True

                    print("Try again...")

                else:

                    print("Error: You have entered an invalid response. Try again.")
                    print()

        if self.weight_in_pounds is not None:

            self.update_weight_and_bmi_record( )

        else:

            pass

        return

    def update_weight_and_bmi_record(self):

        todays_date = date.today().strftime("%d-%m-%Y")

        if todays_date not in self.weight_history:

            self.weight_history[todays_date] = {}

        else:

            pass

        bmi = round(self.weight_in_pounds / (self.POUNDS_PER_KG * self.height_in_metres ** 2), 2)

        self.convert( )

        if self.stones is not None and self.pounds is not None:

            self.weight_history[todays_date]["stones"] = self.stones
            self.weight_history[todays_date]["pounds"] = self.pounds
            self.weight_history[todays_date]["BMI"] = bmi

            with self.json_file.open("w") as file:

                json.dump(self.weight_history, file, indent=4)

        else:

            pass

        return

    def verify_weight(self):

        self.convert( )

        print(f"A valid weight of {self.stones}st {self.pounds}lbs has been entered.")

        verify_answer = input(f"Is this weight correctly entered (Y/N): ")

        return verify_answer

# corrina = { "10-12-2026" : convert(263.4) }
# stephen = { "10-12-2026" : convert(224.8) }
# corrina = { "17-12-2026" : convert(257.7) }
# stephen = { "17-12-2026" : convert(227.5) }
# corrina = { "17-12-2026" : convert(255.9) }
# stephen = { "17-12-2026" : convert(224.8) }

print("####################################################")
print("#                                                  #")
print("#         Weight Loss Record Program               #")
print("#                                                  #")
print("####################################################")
print()

Corrina = WeightRecord("Corrina", 5, 3)

Corrina.update_user_weight()

Stephen = WeightRecord("Stephen", 5, 7)

Stephen.update_user_weight()






