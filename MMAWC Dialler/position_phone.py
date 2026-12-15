import subprocess
import time

apple_script = '''
tell application "Phone"
    activate
end tell

delay 1

tell application "System Events"
    tell process "Phone"
        set position of window 1 to {700, 100}
        set size of window 1 to {500, 700}
    end tell
end tell
'''

result = subprocess.run(
    ["osascript", "-e", apple_script],
    capture_output=True,
    text=True
)

if result.returncode != 0:
    print("ERROR:")
    print(result.stderr)
else:
    print("Phone window positioned.")