# Shared game server (set up by Samuel Sileshi for Milestone 3; every slice adds its own handlers)
#
# WHAT THIS FILE DOES
#   A TCP server that speaks JSON lines. Every connected game gets its OWN THREAD, so many players
#   are served at the same time without waiting for each other (concurrency).
#   Each message has a "type"; the server looks it up in HANDLERS and sends back the handler's reply.
#
# WHAT IT ACCOMPLISHES
#   One place where two or more games meet. Right now it hosts the combat world boss
#   (combat_net.py); teammates plug in their own features the same way.
#
# HOW TEAMMATES ADD THEIR FEATURE
#   1. In your own module, write handler functions: handler(message_dict) -> reply_dict
#   2. Put them in a module-level dict:  HANDLERS = {"your_message_type" : your_handler}
#   3. Add your module's name to FEATURE_MODULES below. Guard shared data with a threading.Lock.
#
# RUN IT
#   python server.py --port 5050
#   then start games with:  python main.py --server localhost:5050

import argparse
import importlib
import json
import socket
import threading

FEATURE_MODULES = ["combat_net", "chest_net", "economy_net"]  # Sami: combat world boss  Youssouf: chests

HANDLERS = {"ping" : lambda message : {"ok" : True, "reply" : "pong"}}

for module_name in FEATURE_MODULES :
    HANDLERS.update(importlib.import_module(module_name).HANDLERS)

# Turn one request line into one reply. A bad message gets an error reply instead of crashing the server.
def process (line) :
    try :
        message = json.loads(line)
        handler = HANDLERS.get(message.get("type"))

        if handler is None :
            return {"ok" : False, "error" : f"unknown message type: {message.get('type')}"}

        return handler(message)
    except Exception as error :
        return {"ok" : False, "error" : str(error)}

# Runs in its own thread for each client: read a line, answer it, repeat until they disconnect.
def serve_client (connection, address) :
    print(f"Client joined: {address}")

    with connection, connection.makefile("rw", encoding = "utf-8") as file :
        try :
            for line in file :
                file.write(json.dumps(process(line)) + "\n")
                file.flush()
        except OSError :
            pass

    print(f"Client left: {address}")

# Accept clients forever; each one is handed to a new daemon thread.
def run_server (host = "0.0.0.0", port = 5050) :
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener :
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind((host, port))
        listener.listen()
        print(f"Dungeon Brawler server listening on {host}:{port} (Ctrl+C to stop)")

        while True :
            connection, address = listener.accept()
            threading.Thread(target = serve_client, args = (connection, address), daemon = True).start()

if __name__ == "__main__" :
    parser = argparse.ArgumentParser(description = "Dungeon Brawler shared server")
    parser.add_argument("--host", default = "0.0.0.0")
    parser.add_argument("--port", type = int, default = 5050)
    args = parser.parse_args()

    try :
        run_server(args.host, args.port)
    except KeyboardInterrupt :
        print("\nServer stopped.")
