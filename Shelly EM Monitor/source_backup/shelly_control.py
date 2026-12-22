import time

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


def wait_for_mode(cloud, timeout=90):
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        try:
            status = shelly_request("status")
            settings = shelly_request("settings")
            last = status.get("cloud" if cloud else "mqtt", {})
            if (last.get("connected") is True
                    and settings["mqtt"]["enable"] == (not cloud)
                    and status["cloud"]["enabled"] == cloud):
                return
        except (requests.RequestException, ValueError, KeyError) as exc:
            last = str(exc)
        time.sleep(2)
    raise RuntimeError(f"Mode connection not confirmed: {last}")


def reboot():
    try:
        shelly_request("reboot")
    except (requests.ConnectionError, requests.Timeout):
        pass  # Device may disconnect before replying.
    time.sleep(5)


def switch_mode(cloud):
    if cloud:
        enable_cloud_mode()
    else:
        enable_mqtt_mode()
    reboot()
    wait_for_mode(cloud)


def download_energy_data():
    response = requests.get(f'{SHELLY_URL}/emeter/0/em_data.csv', timeout=120)
    response.raise_for_status()
    if not response.text.startswith('Date/time UTC,'):
        raise RuntimeError('Invalid CSV: ' + response.text[:100])
    return response.text
