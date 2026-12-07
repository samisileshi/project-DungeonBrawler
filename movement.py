# Written by Wilson Huang

move_log_size : int = 5

def log_move (move_log : list[str], message : str) -> None : # Create a function for keep track of moves,
    move_log.append(message) # Adds the move to the queue

    if len(move_log) > move_log_size: # Check if the amount of moves currently stored is less than the limit
        move_log.popleft() # If the it exceeds the limit pop the first move.

def print_move_log (move_log : list[str]) -> None : # Function to print the move logs
    print("\nRecent moves:")

    if not move_log :
        print("No moves have been made yet.")
        return

    for entry in move_log :
        print("-", entry)


def movement (player_name : str, player_pos : list[int], board : dict[tuple[int, int], dict[str, dict[str, str]]], move_log : list[str] = None) -> list[int] :
    # Display movement inputs.
    print("[W] Up")
    print("[A] Left")
    print("[S] Down")
    print("[D] Right")
    print("[L] Recent Moves")
    print("[Q] Quit")

    print("\nPlease choose a direction to move.")
    new_x : int = player_pos[0]
    new_y : int = player_pos[1]
    choice : str = ""
    # Ask for the movement input from player.
    while choice not in ["w", "a", "s", "d"] :
        choice = input("> ").lower()

        match choice :
            case "w" : # Character moves 1 tile upwards.
                new_y = player_pos[1] - 1 # -1 Because since its in the terminal the bottom is the highest number you need to go -1 line down to go up.
            case "a" :
                new_x = player_pos[0] - 1 # Charcter moves 1 tile to the left.
            case "s" :
                new_y = player_pos[1] + 1 # Character moves 1 tile downwards.
            case "d" :
                new_x = player_pos[0] + 1 # Character moves 1 tile to the right.
            case "l" :
                print_move_log(move_log)
                return player_pos
            case "q" :
                print("\nLeaving movement.")
                return None
            case _ :
                print("\nInvalid input. Please enter W, A, S, D, L or Q.")

    # If the player is not within these bounds of the 4x3 grid, tell them they hit a wall and return the position of the player.
    if not 0 <= new_x <= 3 or not 0 <= new_y <= 2 :
        print("\nMovement blocked, you hit the dungeon wall.", end = "", flush = True)
        return player_pos

    # Check what is between this room and the next one. "exits" is filled in by main.py: "wall", "door" (closed) or "open".
    exit_state : str = board.get(tuple(player_pos), {}).get("exits", {}).get(choice)

    if exit_state == "wall" :
        print("\nA wall blocks the way.", end = "", flush = True)
        return player_pos

    if exit_state == "door" :
        print("\nThe door is closed. Open it first.", end = "", flush = True)
        return player_pos

    # Update the player position after an input was decided and return where the player has moved to.
    player_pos = [new_x, new_y]
    print("\n" + player_name, "moved to cell (" + str(new_x) + ", " + str(new_y) + ")!", end = "", flush = True)
    log_move(move_log, player_name + " moved to cell (" + str(new_x) + ", " + str(new_y) + ")")

    return player_pos