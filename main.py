# Entry point for the group project: `python main.py` starts a 2-player game in the terminal.
#
# WHAT THIS FILE DOES
#   Builds the dungeon (Ibrahim's dungeon_map), places items and rooms, then runs the turn loop.
#   Each turn a player can move (Wilson), open doors and pick up items (Wilson), which starts a
#   fight behind the door (Sami), use the inventory / shop / stats / inspect menus (Wilson),
#   see the Door Menu (Youssouf), pause (Ibrahim) or check the online world boss (Sami).
#   Walking into a room can set off a trap / mystery / shrine (Obaidullah) or a contested chest (Youssouf).
#   The game ends when someone finds the escape door (Youssouf), the dungeon timer runs out
#   (Ibrahim) or a player quits; then the final results are shown.
#
# RUN IT
#   python main.py [-d rookie|adventurer|"dungeon master"] [-e ESCAPE_CHANCE] [-t MINUTES]
#                  [--p1 NAME] [--p2 NAME] [--server HOST:PORT]

# python server.py --port 5050
# python main.py --server localhost:5050 --p1 player1 --p2 player2

# By Youssouf: Command line argument to set the difficulty by setting the chance to find an escape door at the start of the game
import argparse
from argparse import ArgumentParser, Namespace
import json
import os
import threading

from combat import fight_door, random_door_type # Sami: door combat (see combat.py header for what else you can call)
from door import *
from escape_sys import *
from game_state import GameState as BaseGameState
from event_log import EventLog

class GameState(BaseGameState) :
    def end_game (self) -> None :
        self.game_over = True

from collections import deque
from playerstats import Player
from inventory import INVENTORY_CAPACITY, load_items, display_equipment_and_inventory, inventory_menu
from economy import shop_menu
import economy
from movement import movement
from selection import selection_and_commits, OPPOSITE
import random
import subprocess
import dungeon_map as dungeonMap # The file was renamed to dungeon_map.py
from inspection import inspect_tile
import client
from chests import Chest                 # Youssouf: contested chests (F16)
from surprises import SurpriseDeck       # Obaidullah: special dungeon events (F15)
from timers import Timer                 # Ibrahim: dungeon timer (F7)
import pause_logic                       # Ibrahim: Tkinter pause menu (F7)
import combat_net                        # Sami: online world boss (Milestone 3 sockets)

def clear_terminal() -> None:
    if os.name == "nt":
        subprocess.run("cls", shell=True, check=False)
    else:
        subprocess.run(["clear"], check=False)

parser : ArgumentParser = ArgumentParser()
parser.add_argument("-e", "--escape-chance", type = int, default = 10, help = "Set the escape door chance.")
parser.add_argument("-d", "--difficulty", choices = ["rookie", "adventurer", "dungeon master"], default = "adventurer", help = "Map generation and combat difficulty.")
parser.add_argument("-t", "--time-limit", type = float, default = 30, help = "Dungeon time limit in minutes.")
parser.add_argument("--p1", default = "Player 1", help = "Name of player 1.")
parser.add_argument("--p2", default = "Player 2", help = "Name of player 2.")
parser.add_argument("--server", help = "HOST:PORT of server.py to join the online world boss (optional).")
args : Namespace = parser.parse_args()

clear_terminal()

game_client = None

if args.server:
    game_client = client.connect(args.server)
    combat_net.connect(args.server)
    
economy.game_client = game_client 

p1 : Player = Player(args.p1) # Creates player 1
p2 : Player = Player(args.p2) # Creates player 2
game : GameState = GameState(p1,p2) # Creates the game with player 1 and 2
p1.coins = p2.coins = 100 # Can change the starting value to whatever this is just temp

for each_player in (p1, p2) :
    setattr(each_player, "name", each_player.username) # Chest code (chests.py) reads player.name

doors : list[Door] = [] # Every door a player opens on the map is added here, so the Door Menu shows its status

dungeon_timer : Timer = Timer(args.time_limit) # When this runs out the game ends and the highest renown wins
surprise_deck : SurpriseDeck = SurpriseDeck()

try : # Keep the history of surprises between games (Obaidullah's save file)
    surprise_deck.load("surprises_save.json")
except (OSError, ValueError, KeyError) :
    pass


escape_system : EscapeSystem = EscapeSystem(escape_chance = args.escape_chance) # Create the escape system and set the chance to escape

items : list[dict] = load_items("items.json") # Generates the shop 

# Create the game event log.
game_log = EventLog()

# Run the event log in the background so it processes events as they happen.
event_thread = threading.Thread(
    target=game_log.process_events,
    daemon=True
)
event_thread.start()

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

dungeonMap.diff = args.difficulty # Sets the difficulty (-d on the command line, "adventurer" by default)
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

    tile["symbol"] = symbol # Remembered so entering the room can trigger its event

    if symbol == "V" :
        tile["chest"] = Chest() # One contested chest per PVP chest room

def show_map (positions : list[list[int]]):
    rows : list[str] = list(dungeonMap.map) # Creates a copy of the map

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

combat_doors : dict = {} # Sami: one Door object per map doorway, so it remembers who cleared / failed it

# Sami (F9-F12): fight whatever is behind a door the player just opened.
#   Winning keeps the door open and counts towards the escape door; losing shuts it again.
def door_fight (player_index : int, pos : list[int], key : str) -> bool :
    neighbour : tuple[int, int] = (pos[0] + room_steps[key][0], pos[1] + room_steps[key][1])
    edge : frozenset = frozenset({tuple(pos), neighbour}) # Same doorway from either side

    if edge not in combat_doors :
        side : str = {"w" : "North", "a" : "West", "s" : "South", "d" : "East"}[key]
        combat_doors[edge] = Door(f"{side} door of room {tuple(pos)}", random_door_type(game.round))
        doors.append(combat_doors[edge]) # Also listed in the Door Menu

    won : bool = fight_door(game.players[player_index], combat_doors[edge], partner = game.players[1 - player_index],
                            round_number = game.round, difficulty = args.difficulty)

    if not won :
        board[tuple(pos)]["exits"][key] = "door"
        board[neighbour]["exits"][OPPOSITE[key]] = "door"
    if won:
        game_log.add_event("door", f"{game.players[player_index].username} completed a door.")
    else:
        game_log.add_event("door", f"{game.players[player_index].username} failed a door.")

    return won

# A player at 0 HP uses a revival if they have one (playerstats.check_revival), otherwise hangs on at 1 HP.
def check_knocked_out (player : Player) -> None :
    if player.hp > 0 :
        return

    if getattr(player, "check_revival")() :
        print(getattr(player, "name", "Player"), "uses a revival and is back at full HP!")
    else :
        player.hp = 1
        print(getattr(player, "name", "Player"), "collapses but crawls on with 1 HP.")

# Run one of Obaidullah's surprises ("mine", "medkit", "fog", "chain mine") on a player.
def run_surprise (player : Player, pick : str) -> None :
    max_hp : int = getattr(player, "maxhp", player.hp)
    stats : dict = {"hp" : player.hp, "max_hp" : max_hp} # surprises.py works on a dictionary
    surprise_deck.apply_surprises(stats, pick)
    player.hp = max(0, min(max_hp, stats["hp"]))
    check_knocked_out(player)

# Open a contested chest with Youssouf's Chest class, then turn its loot / buff into real items and stats.
def open_chest (player : Player, chest : Chest, pos : list[int]) -> None :
    if chest.opened:
        print("This chest has already been opened.")
        return

    # Show the available rewards
    print("Available rewards:")
    for reward_number, reward in enumerate(chest.chest_loot, start=1):
            print(f"{reward_number}. {reward['name']}")
    
    #greedy algorithm from chests.py
    best = chest.recommend_reward(player)

    if best:
        print(f"Recommended: {best['name']}")

    try:
        choice = int(input("Choose a reward (1-3): "))
    except ValueError:
        print("Invalid choice.")
        return

    if choice not in range(1, len(chest.chest_loot) + 1):
        print(f"Invalid choice. Choose a reward from 1 to {len(chest.chest_loot)}.")
        return

    #ask the server whether this chest is available.
    if game_client:
        reply = game_client.request({
            "type": "chest_choice",
            "player": player.username,
            "chest": f"{args.p1}:{args.p2}:{pos[0]}:{pos[1]}",
            "choice": choice
        })

        if reply is None:
            print("Could not contact the server. Chest was not opened.")
            return

        if not reply.get("ok"):
            print(reply.get("error", "Chest could not be opened."))
            return

    # Apply the reward locally after the server approves it.
    access_chest = getattr(chest, "access_chest", None)
    if access_chest is None:
        return

    was_opened = chest.opened
    response = access_chest(player, choice)
    print(response)

    # Only log the event if the chest was successfully opened now.
    if not was_opened and chest.opened:
        game_log.add_event("chest", response)


# Called when a player walks into a room: traps, mystery rooms, shrines and chests do something.
def enter_room (player : Player, pos : list[int]) -> None :
    tile : dict = board[tuple(pos)]
    symbol : str = tile["symbol"]

    if tile.get("trap") : # Traps go off once, then they are disarmed
        print("\nA hidden trap goes off!")
        run_surprise(player, "mine")
        del tile["trap"]
    elif symbol == "?" :
        print("\nSomething stirs in the mystery room...")
        run_surprise(player, surprise_deck.pick())
    elif symbol == "*" and not tile.get("shrine_used") :
        print("\nThe shrine's glow washes over you.")
        run_surprise(player, "medkit")
        tile["shrine_used"] = True
    elif symbol == "V" :
        print()
        open_chest(player, tile["chest"], pos)

# Pause with Ibrahim's Tkinter pause menu. Its Inventory button reads these two module variables.
def pause_game (player : Player, other : Player) -> None :
    pause_logic.inventory = player.inventory
    pause_logic.equipment = player.equipment

    try :
        pause_logic.pause(player, other)
    except Exception as error : # e.g. no display available for Tkinter
        print("\nThe pause window could not open:", error)

positions : list[list[int]] = [[1, 1], [2, 1]] # Set the starting positions
move_logs : list[deque] = [deque(), deque()] # Store the recent moves of the player
winner : Player | None = None # Set when someone finds the escape door

while not game.is_game_over() : # Keeps playing until the game is over
    for i in range(len(game.players)) : # Goes through each player so its turn based
        player : Player = game.players[i] 
        pos : list[int] = positions[i]
        move_log : deque = move_logs[i]
        turn_over : bool = False
        has_moved : bool = False

        if dungeon_timer.is_finished() : # Ibrahim's dungeon timer: nobody escaped in time
            print("\nThe dungeon timer has run out!")
            game.end_game()
            break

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
            print("[10] Pause")
            print("[11] Online Board")
            choice : str = input("> ").strip()

            if choice == "1" :
                if has_moved :
                    print("\nYou have already moved this turn.")
                else :
                    start_pos : list[int] = list(pos)
                    movement(player.username, pos, board, move_log)
                    has_moved = (pos != start_pos)
                    print()

                    if has_moved :
                        enter_room(player, pos) # Trap / mystery / shrine / chest events
                print()

            elif choice == "2" :
                tile : dict = board[tuple(pos)]
                item_before = tile["item"]
                exits_before : dict = dict(tile["exits"]) # Sami: remember which doors were still closed

                if item_before is not None and len(player.inventory) >= INVENTORY_CAPACITY :
                    print("\nYour inventory is full.")
                else :
                    selection_and_commits(player.username, pos, board)
                    print()

                    if item_before is not None and tile["item"] is None :
                        player.inventory.append(next(it for it in items if it["name"] == item_before))

                    # Sami: a door that just went from closed to open starts a fight; losing ends the turn
                    for key in room_steps :
                        if exits_before[key] == "door" and tile["exits"][key] == "open" and not door_fight(i, pos, key) :
                            turn_over = True

            elif choice == "3" :
                if doors :
                    try :
                        doors[0].door_menu(doors)
                    except IndexError : # door.py accepts one number past the last door
                        print("\nInvalid door number.")
                else :
                    print("\nNo doors have been opened yet.")

            elif choice == "4" :
                inventory_menu(player)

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
                game.end_game()
                turn_over = True

            elif choice == "10" :
                pause_game(player, game.players[1 - i])

            elif choice == "11" :
                combat_net.show_board()

            else :
                print("\nInvalid choice.")

        player.escape_sigils = player.renown // 200 # Youssouf's rule: one escape sigil for every 200 renown

        if game.is_game_over() :
            break

        if escape_system.roll_escape_door(player) == "Escape door found!" :
            print("\n" + player.username, "found the escape door and wins!")
            winner = player
            game.end_game()
            break

    if not game.is_game_over():
        game.next_round()
        game_log.add_event("round", f"Round {game.round} started.")

print("\nGame over.")

# Final results: whoever escaped wins; otherwise the player with the most renown wins.
print("\n==== Final Results ====")

for each_player in game.players :
    print(f"{each_player.username}: {each_player.renown} renown, {each_player.escape_sigils} escape sigils, "
          f"{each_player.doors_completed} doors, {each_player.enemies_defeated} enemies, {each_player.bosses_defeated} bosses")

if winner is None and p1.renown != p2.renown :
    winner = max(game.players, key = lambda each_player : each_player.renown)

print("Winner:", winner.username if winner else "Nobody - it's a tie!")
print(f"\nEscape chance: {args.escape_chance}%")

game_log.event_queue.join()

# Display the complete event history.
print("\n==== Game Event History ====")
game_log.display()

surprise_deck.save("surprises_save.json") # Obaidullah: remember this game's surprises