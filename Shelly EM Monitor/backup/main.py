
import os
import paho.mqtt.client as mqtt

from datetime import datetime


# ====================================================
# MQTT configuration
# ====================================================

MQTT_BROKER = "192.168.0.15"
MQTT_PORT = 1883

MQTT_USERNAME = "shelly"
MQTT_PASSWORD = os.environ.get("MQTT_PASSWORD")

SHELLY_DEVICE_ID = "shellyem-48E72969010B"

MQTT_TOPIC = f"shellies/{SHELLY_DEVICE_ID}/emeter/0/total"


# ====================================================
# Validate MQTT password
# ====================================================

if not MQTT_PASSWORD:
    raise RuntimeError(
        "MQTT_PASSWORD environment variable is not set."
    )


# ====================================================
# MQTT callbacks
# ====================================================

def on_connect(client, userdata, flags,
               reason_code, properties):

    if reason_code == 0:

        print("Connected to MQTT broker.")

        client.subscribe(MQTT_TOPIC)

        client.publish(
            f"shellies/{SHELLY_DEVICE_ID}/command",
            "update"
        )

    else:

        print(f"Connection failed: {reason_code}")


def on_message(client, userdata, message):

    try:

        energy_wh = float(message.payload.decode())

        energy_kwh = energy_wh / 1000.0

        timestamp = datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        )

        print(f"{timestamp} | Energy: {energy_kwh:.6f} kWh")

    except ValueError as error:

        print(f"Invalid energy measurement: {error}")


# ====================================================
# Main program
# ====================================================

def main():

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2
    )

    client.username_pw_set(
        MQTT_USERNAME,
        MQTT_PASSWORD
    )

    client.on_connect = on_connect

    client.on_message = on_message

    try:

        client.connect(
            MQTT_BROKER,
            MQTT_PORT,
            keepalive=60
        )

        client.loop_forever()

    except KeyboardInterrupt:

        print("\nDisconnecting from MQTT broker.")

    finally:

        client.disconnect()


if __name__ == "__main__":

    main()
