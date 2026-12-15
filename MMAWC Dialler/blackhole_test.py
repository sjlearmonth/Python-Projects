import pyaudio
import audioop

DEVICE_NAME = "MacBook Pro + BlackHole 2ch"

p = pyaudio.PyAudio()

device_index = None

for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)

    print(
        f"{i}: {info['name']} "
        f"(inputs={info['maxInputChannels']}, "
        f"outputs={info['maxOutputChannels']})"
    )

    if info["name"] == DEVICE_NAME:
        device_index = i

if device_index is None:
    raise RuntimeError("BlackHole 2ch not found")

info = p.get_device_info_by_index(device_index)

print()
print("**************************************")
print("RECORDING FROM:", info["name"])
print("DEVICE INDEX:", device_index)
print("**************************************")
print()

stream = p.open(
    format=pyaudio.paInt16,
    channels=1,
    rate=48000,
    input=True,
    input_device_index=device_index,
    frames_per_buffer=1024
)

try:
    while True:

        data = stream.read(
            1024,
            exception_on_overflow=False
        )

        rms = audioop.rms(data, 2)

        print(f"\rBlackHole RMS: {rms:6}", end="")

except KeyboardInterrupt:
    pass

finally:
    stream.stop_stream()
    stream.close()
    p.terminate()

print("\nStopped.")