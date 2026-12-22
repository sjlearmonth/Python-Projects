import os
import signal
import subprocess
import sys
import threading
import traceback
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from queue import Queue, Empty
from energy_monitor_gui import EnergyMonitorGUI
from shelly_control import switch_mode


def get_password():
    password = os.environ.get('MQTT_PASSWORD')
    if not password:
        password = subprocess.check_output([
            '/usr/bin/security', 'find-generic-password',
            '-a', 'shelly', '-s', 'ShellyEM-MQTT', '-w'
        ], text=True).rstrip('\n')
    if not password:
        raise RuntimeError('MQTT password is empty.')
    return password


def progress(root, text, operation):
    """Run blocking work off the Tk thread and wait for its result."""
    window = tk.Toplevel(root)
    window.title('Shelly EM Monitor')
    window.geometry('440x140')
    window.protocol('WM_DELETE_WINDOW', lambda: None)
    ttk.Label(window, text=text, wraplength=400).pack(pady=20)
    bar = ttk.Progressbar(window, mode='indeterminate', length=175)
    bar.pack(pady=10)
    bar.start(35)
    results = Queue()

    def worker():
        try:
            operation()
            results.put(None)
        except Exception as exc:
            results.put(exc)

    outcome = []

    def poll():
        try:
            outcome.append(results.get_nowait())
        except Empty:
            window.after(100, poll)
            return
        bar.stop()
        window.destroy()

    threading.Thread(target=worker, daemon=True).start()
    window.after(100, poll)
    root.wait_window(window)
    if outcome[0] is not None:
        raise outcome[0]


def main():
    root = tk.Tk()
    root.withdraw()
    app = None
    attempted = False
    stopping = False
    result = 0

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
    root.protocol('WM_DELETE_WINDOW', request_stop)
    if root.tk.call('tk', 'windowingsystem') == 'aqua':
        root.createcommand('::tk::mac::Quit', request_stop)
    try:
        password = get_password()
        attempted = True
        print('Switching Shelly to MQTT mode...', flush=True)
        progress(root, 'Connecting Shelly to MQTT. Please wait…',
                 lambda: switch_mode(cloud=False))
        if not stopping:
            app = EnergyMonitorGUI(root, password)
            root.deiconify()
            root.after(100, check_stop)
            root.mainloop()
    except Exception as exc:
        traceback.print_exc()
        messagebox.showerror('Shelly EM Monitor', str(exc), parent=root)
        result = 1
    finally:
        root.withdraw()
        # Prevent GUI quit callbacks from interrupting restoration.
        if root.tk.call('tk', 'windowingsystem') == 'aqua':
            root.createcommand('::tk::mac::Quit', request_stop)
        root.unbind_all('<Command-q>')
        if attempted:
            def restore():
                try:
                    if app is not None:
                        app.stop_mqtt()
                finally:
                    switch_mode(cloud=True)
            try:
                print('Restoring Shelly Cloud...', flush=True)
                progress(root, 'Restoring Shelly Cloud. Please wait…', restore)
                print('Shelly Cloud connected.', flush=True)
            except Exception as exc:
                traceback.print_exc()
                messagebox.showerror('Cloud restoration failed', str(exc), parent=root)
                result = 1
        root.destroy()
    return result


if __name__ == '__main__':
    log_dir = Path.home() / 'Library' / 'Logs' / 'ShellyEMMonitor'
    log_dir.mkdir(parents=True, exist_ok=True)
    with (log_dir / 'application.log').open('a', buffering=1) as log:
        sys.stdout = sys.stderr = log
        from datetime import datetime
        print(f'\nApplication started: {datetime.now().isoformat()}')
        try:
            result = main()
        except Exception:
            traceback.print_exc()
            result = 1
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__
    sys.exit(result)
