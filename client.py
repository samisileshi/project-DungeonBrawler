# Shared network client (set up by Samuel Sileshi for Milestone 3; every slice can use it)
#
# WHAT THIS FILE DOES
#   Opens one TCP connection to `server.py` and sends JSON messages, one per line:
#     `{"type" : "<message type>", ...your fields...}`  ->  server  ->  `{"ok" : true/false, ...}`
#
# WHAT IT ACCOMPLISHES
#   Gives every feature one simple way to talk to the server: `request(dict)` -> `dict`.
#   If the server is down, `connect()` returns None and the game keeps working offline.
#
# WHAT TEAMMATES CAN CALL
#   `connect("host:port")`      -> `GameClient`, or `None` if the server cannot be reached
#   `GameClient.request(dict)`  -> the server's reply as a `dict` (`None` if the connection dropped)
#   To add your own message: put a handler in your own module's `HANDLERS` dict and list that module in `server.py`'s
#   FEATURE_MODULES (see `combat_net.py` for an example).
#
# RUN ON ITS OWN (look at the online leaderboard):
#       `python client.py --server localhost:5050`

from typing import Any
from argparse import ArgumentParser, Namespace
from socket import socket, create_connection
from threading import Lock
from io import TextIOWrapper
from json import loads, dumps

DEFAULT_PORT : int = 5050

class GameClient :
    def __init__ (self : GameClient, host : str, port : int, timeout : int = 5) -> None :
        self.sock : socket = create_connection((host, port), timeout = timeout)
        self.file : TextIOWrapper = self.sock.makefile("rw", encoding = "utf-8")
        # FIXME: you don't need to call the lock, so just use "with Lock()" instead of creating a lock object.
        #   -Ibrahim
        self.lock = Lock()  # one request/reply at a time, even if several threads share the client

    # Send one message and wait for its one-line JSON reply.
    def request (self : GameClient, message : dict[str, Any]) -> Any :
        with self.lock :
            try :
                self.file.write(dumps(message) + "\n")
                self.file.flush()
                line : str = self.file.readline()

                return loads(line) if line else None
            except (OSError, ValueError) :
                return None

    def close(self : GameClient) -> None :
        try :
            self.sock.close()
        except OSError :
            pass

# `host:port` (or just `"host"`) -> connected `GameClient`, or `None` so the caller can play offline.
def connect (address : str) -> GameClient :
    host : str = address.split(":")[0]
    port : int = int(address.split(":")[1])

    try :
        game_client : GameClient = GameClient(host or "localhost", port or DEFAULT_PORT)
        print(f"[Online] Connected to {host or "localhost"}:{port or DEFAULT_PORT}", end = "", flush = True)

        return game_client
    except (OSError, ValueError) as error :
        print(f"[Online] Could not reach the server at {address} ({error}). Playing offline.", end = "", flush = True)

        return None

if __name__ == "__main__" :
    from combat_net import combat_connect, show_board

    parser : ArgumentParser = ArgumentParser(description = "Show the online world boss leaderboard")
    parser.add_argument("-s", "--server", default = f"localhost:{DEFAULT_PORT}", help = "HOST:PORT of server.py")
    args : Namespace = parser.parse_args()

    if combat_connect(args.server) :
        show_board()