#!/bin/zsh

cd "$(dirname "$0")" || exit 1

MQTT_PASSWORD="$(security find-generic-password \
    -a "shelly" \
    -s "ShellyEM-MQTT" \
    -w)" || exit 1

if [[ -z "$MQTT_PASSWORD" ]]; then
    echo "Unable to retrieve MQTT password."
    exit 1
fi

export MQTT_PASSWORD

exec .venv/bin/python -u main.py
