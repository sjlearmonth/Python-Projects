
import requests


SHELLY_IP = "192.168.0.21"

SHELLY_URL = f"http://{SHELLY_IP}"


# Send an HTTP request to the Shelly EM
def shelly_request(endpoint, params=None):

    response = requests.get(
        f"{SHELLY_URL}/{endpoint}",
        params=params,
        timeout=10
    )

    response.raise_for_status()

    return response.json()


# Disable Shelly Cloud and enable MQTT
def enable_mqtt_mode():

    print("Disabling Shelly Cloud...")

    shelly_request(
        "settings/cloud",
        {"enabled": "false"}
    )

    print("Enabling MQTT...")

    shelly_request(
        "settings",
        {"mqtt_enable": "true"}
    )


# Disable MQTT and enable Shelly Cloud
def enable_cloud_mode():

    print("Disabling MQTT...")

    shelly_request(
        "settings",
        {"mqtt_enable": "false"}
    )

    print("Enabling Shelly Cloud...")

    shelly_request(
        "settings/cloud",
        {"enabled": "true"}
    )
