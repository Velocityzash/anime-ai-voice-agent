from pythonosc.dispatcher import Dispatcher
from pythonosc import osc_server


def print_osc_message(address, *args):
    """Print any received OSC message to stdout for debugging."""
    print(f"Received OSC message at {address} with arguments: {args}")


dispatcher = Dispatcher()
dispatcher.map("/*", print_osc_message)  # Listen to all OSC addresses

# OSC server listens on all interfaces
ip = "0.0.0.0"
port = 39539
server = osc_server.ThreadingOSCUDPServer((ip, port), dispatcher)

print(f"OSC debug listener started on {ip}:{port}")
print("Waiting for VMC messages... (Ctrl+C to stop)")
server.serve_forever()
