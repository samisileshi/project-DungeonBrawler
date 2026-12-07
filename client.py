# Shared network client (set up by Samuel Sileshi for Milestone 3; every slice can use it)
#
# WHAT THIS FILE DOES
#   Opens one TCP connection to server.py and sends JSON messages, one per line:
#     {"type" : "<message type>", ...your fields...}  ->  server  ->  {"ok" : true/false, ...}
#
# WHAT IT ACCOMPLISHES
#   Gives every feature one simple way to talk to the server: request(dict) -> dict.
#   If the server is down, connect() returns None and the game keeps working offline.
#
# WHAT TEAMMATES CAN CALL
#   connect("host:port")      -> GameClient, or None if the server cannot be reached
#   GameClient.request(dict)  -> the server's reply as a dict (None if the connection dropped)
#   To add your own message: put a handler in your own module's HANDLERS dict and list that
#   module in server.py's FEATURE_MODULES (see combat_net.py for an example).
#
# RUN ON ITS OWN (look at the online leaderboard):
#   python client.py --server localhost:5050

import argparse
import json
import socket
import threading

DEFAULT_PORT = 5050

class GameClient :
    def __init__ (self, host, port, timeout = 5) :
        self.sock = socket.create_connection((host, port), timeout = timeout)
        self.file = self.sock.makefile("rw", encoding = "utf-8")
        self.lock = threading.Lock()  # one request/reply at a time, even if several threads share the client

    # Send one message and wait for its one-line JSON reply.
    def request (self, message) :
        with self.lock :
            try :
                self.file.write(json.dumps(message) + "\n")
                self.file.flush()
                line = self.file.readline()

                return json.loads(line) if line else None
            except (OSError, ValueError) :
                return None

    def close (self) :
        try :
            self.sock.close()
        except OSError :
            pass

# "host:port" (or just "host") -> connected GameClient, or None so the caller can play offline.
def connect (address) :
    host, _, port = address.partition(":")

    try :
        game_client = GameClient(host or "localhost", int(port or DEFAULT_PORT))
        print(f"[Online] Connected to {host or 'localhost'}:{port or DEFAULT_PORT}")

        return game_client
    except (OSError, ValueError) as error :
        print(f"[Online] Could not reach the server at {address} ({error}). Playing offline.")

        return None

if __name__ == "__main__" :
    import combat_net

    parser = argparse.ArgumentParser(description = "Show the online world boss leaderboard")
    parser.add_argument("--server", default = f"localhost:{DEFAULT_PORT}", help = "HOST:PORT of server.py")
    args = parser.parse_args()

    if combat_net.connect(args.server) :
        combat_net.show_board()
