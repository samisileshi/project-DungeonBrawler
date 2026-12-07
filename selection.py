# How far one step in each direction moves a player, and which side of the next room the door is on.
from typing import Any

DIRECTIONS : dict[str, tuple[int, int]] = {"w" : ( 0, -1),
                                           "a" : (-1,  0),
                                           "s" : ( 0,  1),
                                           "d" : ( 1,  0)}
OPPOSITE : dict[str, str] = {"w" : "s",
                             "a" : "d",
                             "s" : "w",
                             "d" : "a"}

def selection_and_commits (player_name : str, target_pos : list[int], board : dict[tuple[int, int], dict[str, Any]]) -> None :
    # If the player is is interacting with a cell that does not exist, return.
    if tuple(target_pos) not in board :
        print("There is nothing in this cell.", end = "", flush = True)
        return

    # Get the information of the targeted cell.
    tile_data : dict[str, Any] = board[tuple(target_pos)]

    # Provide the menu.
    print(player_name, "Target Selection.")
    print("[1] Open the Door.")
    print("[2] Interact with Item.")

    # Gather the players input.
    choice : str = input("> ")

    match choice :
        case "1" :
            # Ask which side of the room the door is on.
            print("\nWhich direction is the door?")
            print("[W] Up, [A] Left, [S] Down, [D] Right")
            direction : str = input("> ").lower()

            # "exits" is filled in by main.py: "wall", "door" (closed) or "open".
            exits : dict[str, str] = tile_data.get("exits", {})

            if direction not in DIRECTIONS :
                print("\nInvalid direction.", end = "", flush = True)
            elif exits.get(direction) == "open" :
                print("\nThat door is already open.", end = "", flush = True)
            elif exits.get(direction) != "door" : # If there is no door on that side, return.
                print("\nThere is no door that way.", end = "", flush = True)
            else :
                # Confirm that this is the action the player wants.
                print("\nConfirm that this is the action you wish to proceed with. Y/N")
                confirm : str = input("> ").lower()

                if confirm == "y" :
                    exits[direction] = "open"

                    # Open the other side of the door too, so it can be walked through both ways.
                    neighbour : dict[str, Any] = board.get((target_pos[0] + DIRECTIONS[direction][0], target_pos[1] + DIRECTIONS[direction][1]))

                    if neighbour :
                        neighbour["exits"][OPPOSITE[direction]] = "open"

                    print("\nYou have opened the door.", end = "", flush = True)
                else:
                    print("\nAction Cancelled.", end = "", flush = True)

        case "2" :
            if not tile_data.get("item") : # If there is no item, return.
                print("\nThere is no item on this tile.", end = "", flush = True)
            else :
                # Gather the item information.
                item_name : str = tile_data["item"]

                # Confirm that this is the action the player wants.
                print("\nConfirm that this is the action you wish to proceed with. Y/N")
                confirm : str = input("> ").lower()

                if confirm == "y" :
                    # If the item at the tile does not match the item name, it means that the other player has taken the item.
                    if tile_data.get("item") is not item_name :
                        print("\nAnother player has taken this item.", end = "", flush = True)
                    else:
                        print("\nYou have succesfully picked the item:", item_name, end = "", flush = True)

                        # Removes the item from the board to prevent duplicate items.
                        tile_data["item"] = None
                else :
                    print("\nAction Cancelled.", end = "", flush = True)
        case _ :
            print("\nInvalid Selection.", end = "", flush = True)