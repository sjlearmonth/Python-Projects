import speech_recognition as sr
# PHRASE = "you have reached your maximum entries"


PHRASE = "maximum"

BLACKHOLE_DEVICE = 3

recognizer = sr.Recognizer()

with sr.Microphone(
    device_index=BLACKHOLE_DEVICE,
    sample_rate=48000
) as source:

    print("Listening to incoming call audio...")

    # Avoid ambient-noise calibration because this is routed call audio
    recognizer.energy_threshold = 100
    recognizer.dynamic_energy_threshold = True

    while True:
        try:
            audio = recognizer.listen(
                source,
                timeout=None,
                phrase_time_limit=4
            )

            text = recognizer.recognize_google(audio).lower()

            print("Heard:", text)

            if PHRASE in text:
                print()
                print("********************************")
                print("PHRASE DETECTED!")
                print("********************************")
                break

        except sr.UnknownValueError:
            # Audio was heard, but Google could not understand it
            pass

        except sr.RequestError as e:
            print("Speech recognition error:", e)
            break