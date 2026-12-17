import socket

HOST = "192.168.0.21"
PORT = 80

try:

    with socket.create_connection((HOST, PORT), timeout=5):

        print("Connection successful")

except OSError as error:

    print(f"Connection failed: {error}")