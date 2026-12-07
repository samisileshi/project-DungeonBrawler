def inspect_tile (player_name : str, player_pos : list[int], board : dict[tuple[int, int], dict[str, str]]) -> None :
    x : int = player_pos[0] # Get the player position and set it to x.
    y : int = player_pos[1] # Get the player position and set it to y.

    # Provide a menu.
    print(player_name, "Inspecting Menu")
    print("[1] Inspect current cell (" + str(x) + ", " + str(y) + ")")
    print("[2] Inspect adjacent cell (Up/Down/Left/Right)")
    target_x : int = x
    target_y : int = y

    # Gather player input.
    choice : str = input("> ")

    while choice != "1" and choice != "2" :
        print("\nInvalid input, please enter 1 or 2.")
        choice = input("> ")

    if choice == "2" :
        print("\nWhich direction would you like to inspect?")
        print("[W] Up, [A] Left, [S] Down, [D] Right")
        direction_choice : str = ""

        while direction_choice not in ["w", "a", "s", "d"] :
            direction_choice = input("> ").lower()

            match direction_choice :
                case "w" :
                    target_y = y - 1 # Character moves 1 tile upwards.
                case "a" :
                    target_x = x - 1 # Character moves 1 tile left.
                case "s" :
                    target_y = y + 1 # Character moves 1 tile downwards.
                case "d" :
                    target_x = x + 1 # Character moves 1 tile right.
                case _ :
                    print("\nInvalid direction, please enter W, A, S or D.")

    # Check if the target is within the 4x3 board, if not, it is a dungeon wall.
    if not 0 <= target_x <= 3 or not 0 <= target_y <= 2 :
        print("\nYou feel a cold hard surface, but it is just the dungeon wall.", end = "", flush = True)
        return

    # If the tile the player is within the board, get the tile_data at that coordinate.
    if (target_x, target_y) in board :
        tile_data : dict[str, str] = board[(target_x, target_y)]

        # Print the location and description of the tile.
        print("\nLocation:", tile_data.get("Name", "Room"))
        print("Description:", tile_data.get("Description", "Nothing abnormal"))

        if tile_data.get("door") :
            print("Door:", tile_data["door"])

        # If the tile_data is a trap, tell the player they have found a trap and the type of trap.
        if tile_data.get("trap") :
            print("WARNING: You have found a trap:", tile_data["trap"] + "!")
        else :
            print("Traps were not found.")

        # If the tile_data is an item, tell the player the item they found.
        if tile_data.get("item") :
            print("ITEM FOUND: You have found a", tile_data["item"] + "!")
        else :
            print("No items found.")
    # If it's an ordinary room, skip everything.
    else :
        print("\nThis tile is an empty room.")