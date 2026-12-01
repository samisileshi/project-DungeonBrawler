#Written by Youssouf Tive Madi
import socket
import threading
import json
from player import Player
from chests import Chest
from event_log import EventLog

#IP address and port
HOST, PORT = "127.0.0.1", 50007
DATA_SIZE = 1024


#handles messages from connected client
def handle_mes(conn, addr, players, chests, game_log):
    print(f"Connection from {addr}")

    with conn:
        while True:
            data = conn.recv(DATA_SIZE)
            if not data:
                break

            try:
                #turns the json into a dict
                message = json.loads(data.decode())

                #which action the client put
                if message["action"] == "chest_choice":

                    player_name = message["player"]
                    chest_name = message["chest"]
                    choice = message["choice"]

                    # Find the player and chest
                    player = players.get(player_name)
                    chest = chests.get(chest_name)

                    if player is None:
                        resp = "Player not found."
                    if chest is None:
                        resp = "Chest not found."

                    else:
                        #in the main branch the players will be able to selects choice
                        resp = chest.access_chest(player, choice, game_log)

                else:
                    resp = "None"

            except (KeyError, ValueError, TypeError):
                resp = "Invalid message."

            #sends back to the client the encoded response
            conn.sendall(resp.encode())

    print(f"Disconnected")


def start_server(players, chests, game_log):

    #processes game events
    event_thread = threading.Thread(
        target=game_log.process_events,
        daemon=True
    )
    event_thread.start()

    #the server socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print("Listening for connections...")

        while True:
            #waits for a client to connect
            conn, addr = server.accept()

            #gives each client their thread
            client_thread = threading.Thread(
                target = handle_mes ,
                args = (conn, addr, players, chests, game_log)
            )

            client_thread.start()

#demo
def main():
    player_one = Player("Player 1")
    player_two = Player("Player 2")

    #chest
    chest_one = Chest()

    players = {
        "Player 1": player_one,
        "Player 2": player_two
    }
    chests = {
        "chest1": chest_one
    }

    game_log = EventLog()

    #server
    start_server(players, chests, game_log)


if __name__ == "__main__":
    main()
