import subprocess
import time

subprocess.run([
    "osascript",
    "-e",
    'tell application "Phone" to activate'
])

time.sleep(2)

print("Phone app activated.")