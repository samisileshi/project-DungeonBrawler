#Written by Youssouf Tive Madi
import socket
import json

#IP address and port
HOST, PORT = "127.0.0.1", 50007
DATA_SIZE = 1024


#sends a chest choice to the server
def choose_chest_reward(player_name, chest_name, choice):

    #creates the message
    message = {
        "action": "chest_choice",
        "player": player_name,
        "chest": chest_name,
        "choice": choice
    }

    #connects to the server
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((HOST, PORT))

        #sends the message as JSON
        client.sendall(json.dumps(message).encode())

        #receives the server's response
        reply = client.recv(DATA_SIZE)

        print("Server response:", reply.decode())


#demo
choose_chest_reward("Player 1", "chest1", 2)
