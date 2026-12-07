# Ibrahim Mian
# Mon, Sep 28, 2026
# 1.0

from random import random, choice
from argparse import ArgumentParser, Namespace
from os import system, name

clear_terminal : function = lambda : system("clear" if name != "nt" else "cls")

legend : dict[str, str] = {"door"            : "D",
                           "open door"       : "d",
                           "maybe door"      : "~",
                           "horizontal wall" : "-",
                           "vertical wall"   : "|",
                           "wall junction"   : "+",
                           "empty"           : " ",
                           "maybe entity"    : "#",
                           "null cell"       : "0",

                           "basic enemy"     : "e",
                           "elite enemy"     : "E",
                           "boss"            : "B",

                           "player 1"        : "1",
                           "player 2"        : "2",

                           "chest"           : "C",
                           "looted chest"    : "c",
                           "pvp chest"       : "V",

                           "safe zone"       : "S",
                           "shop"            : "$",
                           "shrine"          : "*",

                           "arena"           : "A",
                           "trap"            : "!",

                           "mystery"         : "?",}

diff_mods : dict[str, dict[str, float]] = {"rookie"         : {"min doors"       : 4,
                                                               "extra door roll" : 0.75,

                                                               "shop roll"       : 0.25,
                                                               "pvp chest roll"  : 0.43,
                                                               "shrine roll"     : 0.58,
                                                               "trap roll"       : 0.70,
                                                               "mystery roll"    : 0.75,
                                                               "safe roll"       : 0.87,
                                                               "pvp roll"        : 0.90},

                                           "adventurer"     : {"min doors"       : 5,
                                                               "extra door roll" : 0.70,

                                                               "shop roll"       : 0.30,
                                                               "pvp chest roll"  : 0.42,
                                                               "shrine roll"     : 0.54,
                                                               "trap roll"       : 0.63,
                                                               "mystery roll"    : 0.75,
                                                               "safe roll"       : 0.90,
                                                               "pvp roll"        : 0.915},

                                           "dungeon master" : {"min doors"       : 6,
                                                               "extra door roll" : 0.65,

                                                               "shop roll"       : 0.35,
                                                               "pvp chest roll"  : 0.43,
                                                               "shrine roll"     : 0.53,
                                                               "trap roll"       : 0.59,
                                                               "mystery roll"    : 0.77,
                                                               "safe roll"       : 0.93,
                                                               "pvp roll"        : 0.935}}

dungeon_map : list[str] = ["+-------------------------------+",
                           "|       |       |       |       |",
                           "|   #   ~   #   ~   #   ~   #   |",
                           "|       |       |       |       |",
                           "|---~---+---~---+---~---+---~---|",
                           "|       |       |       |       |",
                           "|   #   ~   1   ~   2   ~   #   |",
                           "|       |       |       |       |",
                           "|---~---+---~---+---~---+---~---|",
                           "|       |       |       |       |",
                           "|   #   ~   #   ~   #   ~   #   |",
                           "|       |       |       |       |",
                           "+-------------------------------+"]

maybe_doors : list[list[int]] = [          [ 2,  8],           [ 2, 16],           [ 2, 24],
                                 [ 4,  4],           [ 4, 12],           [ 4, 20],           [ 4, 28],
                                           [ 6,  8],           [ 6, 16],           [ 6, 24],
                                 [ 8,  4],           [ 8, 12],           [ 8, 20],           [ 8, 28],
                                           [10,  8],           [10, 16],           [10, 24]          ]

maybe_entities : list[list[int]] = [[ 2,  4], [ 2, 12], [ 2, 20], [ 2, 28],
                                    [ 6,  4],                     [ 6, 28],
                                    [10,  4], [10, 12], [10, 20], [10, 28]]

rooms : list[list[int]] = [[ 2,  4], [ 2, 12], [ 2, 20], [ 2, 28],
                           [ 6,  4], [ 6, 12], [ 6, 20], [ 6, 28],
                           [10,  4], [10, 12], [10, 20], [10, 28]]

def get_cell (coords : list[int] = [0, 0]) -> str :
    if len(coords) != 2 :
        coords = [0, 0]

    return dungeon_map[coords[0]][coords[1]]

def set_cell (coords : list[int] = [0, 0], new_cell : str = legend.get("null cell")) -> None :
    if len(coords) != 2 :
        coords = [0, 0]

    dungeon_map[coords[0]] = dungeon_map[coords[0]][:coords[1]] + new_cell + dungeon_map[coords[0]][coords[1] + 1:]

def generate_map (diff : str = "adventurer") -> None :
    all_rooms_connected : bool = False
    extra_door_roll : float = diff_mods.get(diff).get("extra door roll")
    shop_roll : float = diff_mods.get(diff).get("shop roll")
    pvp_chest_roll : float = diff_mods.get(diff).get("pvp chest roll")
    shrine_roll : float = diff_mods.get(diff).get("shrine roll")
    trap_roll : float = diff_mods.get(diff).get("trap roll")
    mystery_roll : float = diff_mods.get(diff).get("mystery roll")
    safe_roll : float = diff_mods.get(diff).get("safe roll")
    pvp_roll : float = diff_mods.get(diff).get("pvp roll")

    # this checks if each room has at least one door
    while not all_rooms_connected :
        doors_left : int = diff_mods.get(diff).get("min doors")

        for door in maybe_doors :
            set_cell(door, legend.get("maybe door"))

        # generating the minimum number of doors
        while doors_left > 0 :
            door : list[int] = choice(maybe_doors)

            if get_cell(door) is legend.get("maybe door") :
                set_cell(door, legend.get("door"))
                doors_left -= 1

        # rolling for extra doors
        for door in maybe_doors :
            if get_cell(door) is legend.get("maybe door") :
                if 1.00 - random() >= extra_door_roll :
                    set_cell(door, legend.get("door"))
                elif door[0] % 4 == 0 :
                    set_cell(door, legend.get("horizontal wall"))
                else :
                    set_cell(door, legend.get("vertical wall"))

        room_queue : list[int] = [0]
        already_visited : list[int] = []

        while room_queue :
            room : list[int] = rooms[room_queue[0]]
            north_door : list[int] = [room[0] - 2, room[1]]
            north_room : int = room_queue[0] - 4
            east_door : list[int] = [room[0], room[1] + 4]
            east_room : int = room_queue[0] + 1
            south_door : list[int] = [room[0] + 2, room[1]]
            south_room : int = room_queue[0] + 4
            west_door : list[int] = [room[0], room[1] - 4]
            west_room : int = room_queue[0] - 1

            if (get_cell(north_door) is legend.get("door") and north_room not in room_queue
                and north_room not in already_visited) :
                room_queue.append(north_room)
            if (get_cell(east_door) is legend.get("door") and east_room not in room_queue
                and east_room not in already_visited) :
                room_queue.append(east_room)
            if (get_cell(south_door) is legend.get("door") and south_room not in room_queue
                and south_room not in already_visited) :
                room_queue.append(south_room)
            if (get_cell(west_door) is legend.get("door") and west_room not in room_queue
                and west_room not in already_visited) :
                room_queue.append(west_room)

            already_visited.append(room_queue.pop(0))

        all_rooms_connected = len(already_visited) == 12

    # rolling for entity spawns
    for entity in maybe_entities :
        entity_roll : float = 1.00 - random()

        if entity_roll >= pvp_roll :
            set_cell(entity, legend.get("arena"))
        elif entity_roll >= safe_roll :
            set_cell(entity, legend.get("safe zone"))
        elif entity_roll >= mystery_roll :
            set_cell(entity, legend.get("mystery"))
        elif entity_roll >= trap_roll :
            set_cell(entity, legend.get("trap"))
        elif entity_roll >= shrine_roll :
            set_cell(entity, legend.get("shrine"))
        elif entity_roll >= pvp_chest_roll :
            set_cell(entity, legend.get("pvp chest"))
        elif entity_roll >= shop_roll :
            set_cell(entity, legend.get("shop"))
        else :
            set_cell(entity, legend.get("empty"))

def display_map() -> None :
    clear_terminal()
    print("\n".join(dungeon_map), end = "", flush = True)

def print_room_demo() -> None :
    print("Enemy in room: \"" + choice(["A foe", "A fearsome foe", "An ominous figure"])
        + " charges from the gloom!\"")
    print("Chest in room: \"There is a chest in the room. Probably not a mimic.\"")
    print("Looted chest in room: \"Wasn't a mimic.\"")
    print("Door in room (after encounter/loot): \"A door leads " + choice(["north", "east", "south", "west"])
        + ".\"")
    print("Other player in room: \"Oh... it's *that one*.\"", end = "", flush = True)

if __name__ == "__main__" :
    clear_terminal()
    print("MAP GEN DEMO:\n")

    parser : ArgumentParser = ArgumentParser()
    parser.add_argument("-d", "--diff", type = str, default = "",
                        help = "The difficulty decides which set of modifiers are applied for generation.")
    args : Namespace = parser.parse_args()
    diff : str = args.diff.lower()

    while diff not in diff_mods :
        print("Enter a difficulty: \"Rookie\", \"Adventurer\", or \"Dungeon Master\".")
        diff = input("> ").strip().lower()
        clear_terminal()

        if diff not in diff_mods :
            print("Error. ", end = "", flush = True)

    generate_map(diff)
    display_map()