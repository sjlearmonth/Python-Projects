import paho.mqtt.client as mqtt
from datetime import datetime

MQTT_BROKER = "localhost"

MQTT_PORT = 1883

MQTT_USERNAME = "shelly"

# MQTT_PASSWORD = getpass("MQTT password: ")
MQTT_PASSWORD = "gemini1962"

MQTT_TOPIC = "shellies/shellyem-48E72969010B/emeter/0/total"

def on_connect(client, userdata, flags,
               reason_code, properties):

    if reason_code == 0:

        print("Connected to MQTT broker")

        client.subscribe(MQTT_TOPIC)

        print(f"Subscribed to: {MQTT_TOPIC}")

        client.publish(
            "shellies/shellyem-48E72969010B/command",
            "update"
        )


    else:

        print(f"Connection failed: {reason_code}")


def on_message(client, userdata, message):

    timestamp = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    energy_wh = float(message.payload.decode("utf-8"))

    energy_kwh = energy_wh / 1000.0

    print(f"{timestamp} | Energy: {energy_kwh:.6f} kWh")

    timestamp = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    topic = message.topic

    payload = message.payload.decode("utf-8")

    print(f"{timestamp} | {topic} | {payload}")


client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2
)

client.username_pw_set(
    MQTT_USERNAME,
    MQTT_PASSWORD
)

client.on_connect = on_connect

client.on_message = on_message

client.connect(
    MQTT_BROKER,
    MQTT_PORT,
    keepalive=60
)

try:

    client.loop_forever()

except KeyboardInterrupt:

    client.disconnect()

    print("\nMQTT connection closed.")