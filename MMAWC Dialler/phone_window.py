import subprocess

script = '''
tell application "System Events"
    tell process "Phone"
        set output to ""

        repeat with w in windows
            set output to output & "WINDOW: " & (name of w) & return

            repeat with e in entire contents of w
                try
                    set output to output & "  " & (role description of e) & " : " & (name of e) & return
                end try
            end repeat
        end repeat

        return output
    end tell
end tell
'''

result = subprocess.run(
    ["osascript", "-e", script],
    capture_output=True,
    text=True
)

if result.returncode != 0:
    print("AppleScript error:")
    print(result.stderr)
else:
    print(result.stdout)