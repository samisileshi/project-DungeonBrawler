# Entry point for the group project.

#   `python main.py` must run your project at every milestone, so keep this file working
#   from Milestone 1 onward. Replace the placeholder below with your own core loop.

# By Youssouf: Command line argument to set the difficulty by setting the chance to find an escape door at the start of the game
import argparse
import json
import os

from combat_launcher import *
from door import *
from escape_sys import *
from game_state import *
from player import *

from collections import deque
from playerstats import Player
from inventory import INVENTORY_CAPACITY, load_items, display_equipment_and_inventory
from economy import shop_menu
from movement import movement
from selection import selection_and_commits
import random
import dungeonMap
from inspection import inspect_tile 

clear_terminal : function = lambda : os.system("cls" if os.name == "nt" else "clear")

parser : ArgumentParser = argparse.ArgumentParser()
parser.add_argument("-e", "--escape-chance", type = int, default = 10, help = "Set the escape door chance.")
args : Namespace = parser.parse_args()

# FIXME: `main.py` isn't for demos, this is supposed to be the final product!
#   -Ibrahim
def run_sami_combat (argv = None, **kwargs) :
    # The team can call this when combat is enabled; returns the battle result.
    if not ENABLE_COMBAT_DEMO :
        return None

    try :
        return run_combat(argv, **kwargs)
    finally :
        # Reset the opt-in switch after combat, even when something fails.
        disable_combat_demo()

clear_terminal()

p1 : Player = Player("Player 1") # Creates player 1 
p2 : Player = Player("Player 2") # Creates player 2
game : GameState = GameState(p1,p2) # Creates the game with player 1 and 2
p1.coins = p2.coins = 100 # Can change the starting value to whatever this is just temp

doors : list[Door] = [Door("Fire Door", "Combat", 200), Door("Ice Door", "Combat", 200), Door("Boss Door", "Combat", 200)] 


escape_system : EscapeSystem = EscapeSystem(escape_chance = args.escape_chance) # Create the escape system and set the chance to escape 

ENABLE_COMBAT_DEMO : bool = True

items : list[dict] = load_items("items.json") # Generates the shop 


board : dict = {(x, y) : {"door" : None, "item" : None, "shop" : False, "exits" : {}} for x in range(4) for y in range(3)} # Generates the board 
item_tiles : list[tuple[int, int]] = [pos for pos in board if pos not in ((1, 1), (2, 1))] # Tracks each tile, so items cant spawn on players
for tile_pos in random.sample(item_tiles, 4) : # Randomly picks 4 tiles
    board[tile_pos]["item"] = random.choice(items)["name"] # Takes a random item from item.json and puts it on that tile


door_offsets : dict = {"w" : (-2, 0), "s" : (2, 0), "a" : (0, -4), "d" : (0, 4)} # Where the nearest wall/door is 
room_steps : dict = {"w" : (0, -1), "s" : (0, 1), "a" : (-1, 0), "d" : (1, 0)} # Where the player ends up in when they walk through a door

def build_exits ():
    for (x, y), tile in board.items() : # Goes through every tile on the board 
        for key in door_offsets : # Checks each direction 
            cell : str = dungeonMap.get_cell([2 + 4 * y + door_offsets[key][0], 4 + 8 * x + door_offsets[key][1]])

            if cell == "D" : 
                tile["exits"][key] = "door" 
            else :
                tile["exits"][key] = "wall"

def all_rooms_reachable (): # Makes sure that no rooms are unreachable
    to_visit : list[tuple[int, int]] = [(1, 1)] # What rooms we still have to check, starting from 1,1
    seen : list[tuple[int, int]] = [] # What rooms have been checked

    while to_visit : # Keep going until there are no rooms left to visit
        room : tuple[int, int] = to_visit.pop() # Take the room off the stack 
        seen.append(room) # Add it to the seen stack

        for key in room_steps : # Check each direction 
            neighbour : tuple[int, int] = (room[0] + room_steps[key][0], room[1] + room_steps[key][1]) # Checks the room beside the current one

            if board[room]["exits"][key] == "door" and neighbour not in seen and neighbour not in to_visit : # If there is a door in that direction, and hasnt been checked, add it to the list
                to_visit.append(neighbour)

    return len(seen) == len(board) # True only if all the rooms are accounted for

dungeonMap.diff = "adventurer" # Sets the difficulty 
dungeonMap.generate_map() # Generates the map
build_exits() 

while not all_rooms_reachable() : # If all 12 rooms are not accessible recreate the map
    dungeonMap.generate_map()
    build_exits()

dungeonMap.set_cell([6, 12], " ")  # Allows player 1 to spawn in
dungeonMap.set_cell([6, 20], " ") # Allows player 2 to spawn in 


for x in range(4) : # Goes through the entire map 
    for y in range(3) :
        if dungeonMap.get_cell([2 + 4 * y, 4 + 8 * x]) == "$" :
            board[(x, y)]["shop"] = True # Generates the shop

if not any(tile["shop"] for tile in board.values()) : # If the shop was not generated yet, generate it in the top left 
    dungeonMap.set_cell([2, 4], "$")
    board[(0, 0)]["shop"] = True

# Turn each symbol into a name and description so inspect feature can tell you what it does
room_types : dict = {"$" : ("Shop", "A merchant has set up a stall here. You can buy items."),
                     "*" : ("Shrine", "A quiet shrine glows faintly in the corner."),
                     "!" : ("Trapped Room", "The floor here looks suspicious."),
                     "?" : ("Mystery Room", "You can't tell what is in this room."),
                     "V" : ("PVP Chest Room", "A chest sits here. Another player will want it too."),
                     "A" : ("Arena", "An open arena built for fighting other players."),
                     "S" : ("Safe Zone", "A calm room where nobody wants to fight.")}

for (x, y), tile in board.items() : # Goes through the entire map
    symbol : str = dungeonMap.get_cell([2 + 4 * y, 4 + 8 * x]) # Gets what the symbol is in that room
    tile["Name"], tile["Description"] = room_types.get(symbol, ("Empty Room", "Nothing abnormal.")) # Gets the name and description of the room 

    if symbol == "!" :
        tile["trap"] = "Hidden Trap"

def show_map (positions : list[list[int]]):
    rows : list[str] = list(dungeonMap.dungeon_map) # Creates a copy of the map

    for (x, y), tile in board.items() : # Goes through the entire map
        for key in door_offsets : # Check each direction
            if tile["exits"][key] == "open" :  # If the door has been opened 
                row : int = 2 + 4 * y + door_offsets[key][0] 
                col : int = 4 + 8 * x + door_offsets[key][1] 
                rows[row] = rows[row][:col] + "O" + rows[row][col + 1:] # Replace the 'D' with 'O' to indicate open 

    for i in range(len(positions)) : # Goes through the players
        row : int = 2 + 4 * positions[i][1]  
        col : int = 4 + 8 * positions[i][0] # Checks the position of the players 
        marker : str = str(i + 1)

        if rows[row][col] in ("1", "2") : # If they are on the same cell, put X to indicate both
            marker = "X"

        rows[row] = rows[row][:col] + marker + rows[row][col + 1:]

    print("\n".join(rows))

positions : list[list[int]] = [[1, 1], [2, 1]] # Set the starting positions 
move_logs : list[deque] = [deque(), deque()] # Store the recent moves of the player

while not game.is_game_over() : # Keeps playing until the game is over
    for i in range(len(game.players)) : # Goes through each player so its turn based
        player : Player = game.players[i] 
        pos : list[int] = positions[i]
        move_log : deque = move_logs[i]
        turn_over : bool = False
        has_moved : bool = False

        print("\n==== Round", game.round, "-", player.username + "'s Turn ====")

        while not turn_over :
            print()
            show_map(positions)
            print("\n[1] Move")
            print("[2] Select Tile (door / item)")
            print("[3] Door Menu")
            print("[4] Inventory")
            print("[5] Stats")
            print("[6] Shop")
            print("[7] Inspect")
            print("[8] End Turn")
            print("[9] Quit Game")
            choice : str = input("> ").strip()

            if choice == "1" :
                if has_moved :
                    print("\nYou have already moved this turn.")
                else :
                    start_pos : list[int] = list(pos)
                    movement(player.username, pos, board, move_log)
                    has_moved = (pos != start_pos)
                    print()
                print()

            elif choice == "2" :
                tile : dict = board[tuple(pos)]
                item_before = tile["item"]

                if item_before is not None and len(player.inventory) >= INVENTORY_CAPACITY :
                    print("\nYour inventory is full.")
                else :
                    selection_and_commits(player.username, pos, board)
                    print()

                    if item_before is not None and tile["item"] is None :
                        player.inventory.append(next(it for it in items if it["name"] == item_before))

            elif choice == "3" :
                Door.door_menu(player, doors)

            elif choice == "4" :
                display_equipment_and_inventory(player.inventory, player.equipment)

            elif choice == "5" :
                player.display_stats()
                print()

            elif choice == "6" :
                if board[tuple(pos)]["shop"] :
                    shop_menu(player, items)
                else :
                    print("\nThere is no shop on this tile.")

            elif choice == "7" :
                inspect_tile(player.username, pos, board)
                print()

            elif choice == "8" :
                turn_over = True

            elif choice == "9" :
                game.game_over = True
                turn_over = True

            else :
                print("\nInvalid choice.")

        if game.is_game_over() :
            break

        if escape_system.roll_escape_door(player) == "Escape door found!" :
            print("\n" + player.username, "found the escape door and wins!")
            game.game_over = True
            break

    game.next_round()

print("\nGame over.")

print(f"\nEscape chance: {args.escape_chance}%")

# return run_sami_combat() or
result = run_sami_combat()