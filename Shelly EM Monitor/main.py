import os
import signal
import sys
import tkinter as tk
from energy_monitor_gui import EnergyMonitorGUI
from shelly_control import switch_mode


def main():
    password = os.environ.get("MQTT_PASSWORD")
    if not password:
        raise RuntimeError("MQTT_PASSWORD is not set.")
    root = tk.Tk()
    root.withdraw()
    app = None
    attempted = False
    result = 0
    stopping = False

    def request_stop(*args):
        nonlocal stopping
        stopping = True

    def check_stop():
        if stopping:
            root.quit()
        else:
            root.after(100, check_stop)

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    try:
        attempted = True
        print("Switching Shelly to MQTT mode...")
        switch_mode(cloud=False)
        if not stopping:
            app = EnergyMonitorGUI(root, password)
            root.deiconify()
            root.after(100, check_stop)
            root.mainloop()
    except Exception as exc:
        print(f"Application error: {exc}", file=sys.stderr)
        result = 1
    finally:
        try:
            if app is not None:
                app.stop_mqtt()
        finally:
            try:
                root.destroy()
            except tk.TclError:
                pass
            if attempted:
                print("Restoring Shelly Cloud; please wait...")
                try:
                    switch_mode(cloud=True)
                    print("Shelly Cloud connected. Safe to close Terminal.")
                except Exception as exc:
                    print(f"Cloud restoration failed: {exc}", file=sys.stderr)
                    result = 1
    return result


if __name__ == "__main__":
    sys.exit(main())
