import threading
import time


class MyClass:

    def __init__(self):

        self.buffer_loaded = threading.Event()

    def load_buffer(self):

        print(f"Loading data...")

        time.sleep(2)

        self.buffer_loaded.set()

        print("Data loaded.")

    def identify_dialogue(self):

        self.buffer_loaded.wait()

        print("Processing loaded data...")

        time.sleep(2)

        print("Data has been processed.")


obj = MyClass()

worker = threading.Thread(target=obj.identify_dialogue)

worker.start()

obj.load_buffer()

worker.join()