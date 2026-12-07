# Shared game server (set up by Samuel Sileshi for Milestone 3; every slice adds its own handlers)
#
# WHAT THIS FILE DOES
#   A TCP server that speaks JSON lines. Every connected game gets its OWN THREAD, so many players are served at the
#   same time without waiting for each other (concurrency). Each message has a "type"; the server looks it up in
#   `HANDLERS` and sends back the handler's reply.
#
# WHAT IT ACCOMPLISHES
#   One place where two or more games meet. Right now it hosts the combat world boss (`combat_net.py`); teammates plug
#   in their own features the same way.
#
# HOW TEAMMATES ADD THEIR FEATURE
#   1. In your own module, write handler functions: `handler(message_dict)` -> `reply_dict`
#   2. Put them in a module-level `dict`:  `HANDLERS = {"your_message_type" : your_handler}`
#   3. Add your module's name to `FEATURE_MODULES` below. Guard shared data with a `Lock`.
#
# RUN IT
#   `python server.py --port 5050`
#   then start games with:  `python main.py --server localhost:5050`

from typing import Any
from argparse import ArgumentParser, Namespace
from socket import socket, SOL_SOCKET, SO_REUSEADDR
from threading import Thread
from importlib import import_module
from json import loads, dumps

FEATURE_MODULES : list[str] = ["combat_net", "chest_net", "economy_net"]  # Sami: combat world boss  Youssouf: chests

HANDLERS : dict[str, function] = {"ping" : lambda : {"ok"    : True,
                                                     "reply" : "pong"}}

for module_name in FEATURE_MODULES :
    HANDLERS.update(import_module(module_name).HANDLERS)

# Turn one request line into one reply. A bad message gets an error reply instead of crashing the server.
def process (line : str) -> dict[str, Any] :
    try :
        message : Any = loads(line)
        handler : function = HANDLERS.get(message.get("type"))

        if not handler :
            return {"ok"    : False,
                    "error" : f"unknown message type: {message.get('type')}"}

        return handler(message)
    except Exception as error :
        return {"ok"    : False,
                "error" : str(error)}

# Runs in its own thread for each client: read a line, answer it, repeat until they disconnect.
def serve_client (conn : socket, address : str) -> None :
    print(f"\nClient joined: {address}", end = "", flush = True)

    with conn, conn.makefile("rw", encoding = "utf-8") as file :
        try :
            for line in file :
                file.write(dumps(process(line)) + "\n")
                file.flush()
        except OSError :
            pass

    print(f"\nClient left: {address}", end = "", flush = True)

# Accept clients forever; each one is handed to a new daemon thread.
def run_server (host : str = "0.0.0.0", port : int = 5050) -> None :
    listener : socket = socket()

    listener.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    listener.settimeout(1)
    listener.bind((host, port))
    listener.listen()
    print(f"Dungeon Brawler server listening on {host}:{port} (Ctrl+C to stop)", end = "", flush = True)

    try :
        while True :
            try :
                conn, address = listener.accept()
            except TimeoutError :
                continue

            Thread(target = serve_client, args = (conn, address), daemon = True).start()
    except KeyboardInterrupt :
        pass

if __name__ == "__main__" :
    parser : ArgumentParser = ArgumentParser(description = "Dungeon Brawler shared server")
    parser.add_argument("--host", default = "0.0.0.0")
    parser.add_argument("-p", "--port", type = int, default = 5050)
    args : Namespace = parser.parse_args()

    try :
        run_server(args.host, args.port)
    except KeyboardInterrupt :
        print("\nServer stopped.")