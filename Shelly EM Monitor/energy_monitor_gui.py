import csv
import io
import threading
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from queue import Queue, Empty
from shelly_control import download_energy_data

UK = ZoneInfo('Europe/London')
CSV_FILE = Path.home() / 'Library' / 'Application Support' / 'Shelly EM Monitor' / 'em_data.csv'


def calculate(data, day):
    totals = [0.0, 0.0]
    counts = [0, 0]
    seen = set()
    for row in csv.DictReader(io.StringIO(data)):
        utc = datetime.strptime(row['Date/time UTC'], '%Y-%m-%d %H:%M').replace(tzinfo=timezone.utc)
        local = utc.astimezone(UK)
        if local.date() != day or utc in seen:
            continue
        seen.add(utc)
        i = int(local.hour >= 5)
        totals[i] += float(row['Active energy Wh (1)']) / 1000
        counts[i] += 1
    return totals, counts


class EnergyMonitorGUI:
    def __init__(self, root, password=None):
        self.root = root
        self.day = datetime.now(UK).date()
        self.data = None
        self.queue = Queue()
        root.title('Shelly EM Monitor')
        root.geometry('680x650')
        root.configure(bg='#edf2f7')
        self.date = tk.StringVar()
        self.status = tk.StringVar(value='Waiting for data')
        self.live = tk.StringVar(value='MQTT: not configured')
        self.values = [tk.StringVar(value='—') for _ in range(3)]
        tk.Label(root, text='ELECTRICITY MONITOR', bg='#19334b', fg='white', font=('Helvetica', 24, 'bold'), pady=20).pack(fill='x')
        nav = ttk.Frame(root)
        nav.pack(fill='x', padx=20, pady=15)
        ttk.Button(nav, text='◀', command=lambda: self.move(-1)).pack(side='left')
        ttk.Label(nav, textvariable=self.date, font=('Helvetica', 16)).pack(side='left', padx=10)
        ttk.Button(nav, text='▶', command=lambda: self.move(1)).pack(side='left')
        self.refresh_button = ttk.Button(nav, text='Refresh Data', command=self.refresh)
        self.refresh_button.pack(side='right')
        cards = tk.Frame(root, bg='#edf2f7')
        cards.pack(fill='x', padx=20)
        for i, (title, bg, fg) in enumerate([('OFF-PEAK • 00:00–05:00 • 9p/kWh','#e0f3e7','#17613d'),('PEAK • 05:00–00:00 • 33p/kWh','#fff0d7','#995b13'),('TOTAL DAILY COST','#19334b','white')]):
            frame = tk.Frame(cards if i < 2 else root, bg=bg)
            if i < 2:
                frame.pack(side='left', fill='both', expand=True, padx=4)
            else:
                frame.pack(fill='x', padx=24, pady=16)
            tk.Label(frame, text=title, bg=bg, fg=fg, font=('Helvetica', 12, 'bold')).pack(pady=12)
            tk.Label(frame, textvariable=self.values[i], bg=bg, fg=fg, font=('Helvetica', 22, 'bold')).pack(pady=14)
        ttk.Label(root, textvariable=self.live).pack(pady=8)
        ttk.Label(root, textvariable=self.status, wraplength=620).pack(pady=8)
        self.client = None
        root.protocol('WM_DELETE_WINDOW', self.close)
        if root.tk.call('tk', 'windowingsystem') == 'aqua':
            root.createcommand('::tk::mac::Quit', self.close)
        root.bind_all('<Command-q>', lambda event: self.close())
        self.show()
        root.after(100, self.poll)
        root.after(200, self.refresh)
        if password:
            self.start_mqtt(password)

    def move(self, delta):
        self.day = min(self.day + timedelta(days=delta), datetime.now(UK).date())
        self.show()

    def show(self):
        self.date.set(self.day.strftime('%d-%m-%Y'))
        if self.data is None:
            return
        try:
            e, n = calculate(self.data, self.day)
            costs = [e[0]*.09, e[1]*.33]
            for i in range(2):
                self.values[i].set(f'{e[i]:.3f} kWh\n£{costs[i]:.2f}' if n[i] else 'No records')
            self.values[2].set(f'{sum(e):.3f} kWh\n£{sum(costs):.2f}' if sum(n) else 'No records')
            self.status.set(f'{sum(n)} minute records • Available data only • Standing charge excluded')
        except Exception as exc:
            self.status.set(f'Calculation error: {exc}')

    def refresh(self):
        self.refresh_button.configure(state='disabled')
        self.status.set('Downloading historical data…')
        def worker():
            try:
                data = download_energy_data()
                CSV_FILE.parent.mkdir(parents=True, exist_ok=True)
                temporary = CSV_FILE.with_suffix('.tmp')
                temporary.write_text(data, encoding='utf-8')
                temporary.replace(CSV_FILE)
                self.queue.put(('csv', data))
            except Exception as exc:
                self.queue.put(('error', str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def poll(self):
        try:
            while True:
                kind, value = self.queue.get_nowait()
                if kind == 'csv':
                    self.data = value
                    self.refresh_button.configure(state='normal')
                    self.show()
                elif kind == 'error':
                    self.refresh_button.configure(state='normal')
                    self.status.set('Download failed: ' + value)
                else:
                    self.live.set(value)
        except Empty:
            pass
        self.root.after(100, self.poll)

    def start_mqtt(self, password):
        import paho.mqtt.client as mqtt
        topic = 'shellies/shellyem-48E72969010B'
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.username_pw_set('shelly', password)
        def connected(client, userdata, flags, reason_code, properties):
            self.queue.put(('live', f'MQTT: {reason_code}'))
            if reason_code == 0:
                client.subscribe(topic + '/emeter/0/total')
                client.publish(topic + '/command', 'update')
        def message(client, userdata, msg):
            try:
                kwh = float(msg.payload.decode()) / 1000
                self.queue.put(('live', f'MQTT cumulative energy: {kwh:.6f} kWh'))
            except ValueError:
                pass
        self.client.on_connect = connected
        self.client.on_message = message
        self.client.on_disconnect = lambda *args: self.queue.put(('live', 'MQTT: disconnected'))
        self.live.set('MQTT: connecting…')
        self.client.connect_async('192.168.0.15', 1883, 60)
        self.client.loop_start()

    def stop_mqtt(self):
        if self.client:
            try:
                self.client.disconnect()
            finally:
                self.client.loop_stop()
                self.client = None

    def close(self):
        self.root.quit()


if __name__ == '__main__':
    from main import main
    raise SystemExit(main())
