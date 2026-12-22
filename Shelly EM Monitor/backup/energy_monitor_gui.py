
import paho.mqtt.client as mqtt
from datetime import datetime


# MQTT configuration
MQTT_BROKER = "localhost"

MQTT_PORT = 1883

MQTT_USERNAME = "shelly"

MQTT_TOPIC = "shellies/shellyem-48E72969010B/emeter/0/total"

MQTT_COMMAND_TOPIC = "shellies/shellyem-48E72969010B/command"


# MQTT connection callback
def on_connect(client, userdata, flags,
               reason_code, properties):

    if reason_code == 0:

        print("Connected to MQTT broker")

        client.subscribe(MQTT_TOPIC)

        print(f"Subscribed to: {MQTT_TOPIC}")

        client.publish(
            MQTT_COMMAND_TOPIC,
            "update"
        )

    else:

        print(f"Connection failed: {reason_code}")


# MQTT message callback
def on_message(client, userdata, message):

    timestamp = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    topic = message.topic

    payload = message.payload.decode("utf-8")

    try:

        energy_wh = float(payload)

        energy_kwh = energy_wh / 1000.0

        print(
            f"{timestamp} | "
            f"Energy: {energy_kwh:.6f} kWh"
        )

        print(
            f"{timestamp} | {topic} | {payload}"
        )

    except ValueError:

        print(f"Invalid energy measurement: {payload}")


# Electricity monitoring function
def run_monitoring(mqtt_password):

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2
    )

    client.username_pw_set(
        MQTT_USERNAME,
        mqtt_password
    )

    client.on_connect = on_connect

    client.on_message = on_message

    try:

        # Connect to MQTT broker
        client.connect(
            MQTT_BROKER,
            MQTT_PORT,
            keepalive=60
        )

        # Continuously receive MQTT messages
        client.loop_forever()

    finally:

        # Disconnect from MQTT broker
        client.disconnect()

        print("MQTT connection closed.")
