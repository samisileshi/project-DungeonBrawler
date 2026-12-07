# author: Obaidullah Ahmad
from random import random, choice, shuffle
from argparse import ArgumentParser, Namespace
from json import load, dump

from playerstats import Player

surprises : list[str] = ["mine", "medkit", "fog", "chain mine"]

# Average HP each event takes away (medkit heals, so it is negative).
# chain mine: 5 + 5*0.5 + 5*0.25 = 8.75, rounded to 9.
EVENT_DAMAGE : dict[str, int] = {"mine"       : 10,
                                 "chain mine" : 9,
                                 "fog"        : 0,
                                 "medkit"     : -10}

# Total damage allowed in one planned batch of events, per difficulty.
DIFFICULTY_BUDGET : dict[str, int] = {"easy"   : 15,
                                      "normal" : 35,
                                      "hard"   : 60}


# ===== Data structure (M3): Queue of upcoming surprise events =====
# A linked-list queue: enqueue adds at the back, dequeue removes from the front, both O(1). Events come out in the same
# order they were planned (first in, first out), so every player sees the planned sequence.
class Node :
    def __init__ (self : Node, value : str) -> None :
        self.value : str = value
        self.next : Node = None

class EventQueue :
    def __init__(self : EventQueue) -> None :
        self.front : Node = None
        self.back : Node = None
        self.size : int = 0

    def enqueue (self : EventQueue, value : str) -> None :
        node : Node = Node(value)

        if not self.back :      # empty queue: node is both ends
            self.front = node
        else :
            self.back.next = node

        self.back = node
        self.size += 1

    def dequeue(self : EventQueue) -> str :
        if not self.front :
            raise IndexError("dequeue from empty EventQueue")

        node : Node = self.front
        self.front = node.next

        if not self.front :     # queue became empty
            self.back = None

        self.size -= 1
        return node.value

    def peek(self : EventQueue) -> str :
        if not self.front :
            return None

        return self.front.value

    def is_empty(self : EventQueue) -> bool :
        return self.size == 0

    def to_list(self : EventQueue) -> list[str] :
        items : list[str] = []
        node : Node = self.front

        while node :
            items.append(node.value)
            node = node.next
        return items

# ===== OOP: SurpriseDeck class (state = events + history) =====
class SurpriseDeck :
    def __init__(self : SurpriseDeck) -> None :
        self.events : list[str] = surprises
        self.history : list[str] = []
        self.upcoming : EventQueue = EventQueue()   # planned events, drawn in order

    def pick(self : SurpriseDeck) -> str :
        # Draw the next planned event; fall back to random if nothing planned.
        if not self.upcoming.is_empty() :
            return self.upcoming.dequeue()
        return choice(self.events)

    # ===== Algorithm strategy (M3): greedy difficulty balancer =====
    # Plans `count` events so their total damage gets as close as possible to the difficulty's damage budget without
    # going over it. Greedy choice: for each slot, take the MOST damaging event that still fits the remaining budget
    # (each event type at most count // 2 times, so the batch stays varied). Then shuffle so the order is a surprise.
    # Big-O: sorting the k event types is O(k log k); each of the n slots scans at most k types, so O(n * k). k = 4
    # here, so it is O(n).
    def balance_events (self : SurpriseDeck, difficulty : str = "normal", count : int = 6) :
        budget : int = DIFFICULTY_BUDGET[difficulty]
        limit : int = max(1, count // 2)
        # most damaging first (this ordering is what makes it greedy)
        ranked : list[str] = sorted(EVENT_DAMAGE, key = EVENT_DAMAGE.get, reverse = True)
        used : dict[str, int] = {event : 0 for event in ranked}
        plan : list[str] = []

        for _ in range(count) :
            for event in ranked :
                if EVENT_DAMAGE[event] <= budget and used[event] < limit :
                    plan.append(event)
                    used[event] += 1
                    budget -= EVENT_DAMAGE[event]
                    break

        shuffle(plan)

        for event in plan :
            self.upcoming.enqueue(event)

        return plan

    # ===== File I/O: save/load history to a JSON file =====
    def to_dict(self : SurpriseDeck) -> dict[str, list[str]] :
        return {"history" : self.history}

    def save (self : SurpriseDeck, filename : str) -> None :
        with open(filename, "w") as f:
            dump(self.to_dict(), f)

    def load (self : SurpriseDeck, filename : str) -> None :
        with open(filename, "r") as f:
            data : Any = load(f)
        self.history = data["history"]

    # ===== Recursion: chain mine calls itself until depth hits 0 =====
    def chain_mine (self : SurpriseDeck, player : dict[str, int], depth : int) -> None :
        if depth == 0 :  # base case: stop
            return

        player["hp"] -= 5
        print("Chain mine! HP -5")

        if 1.00 - random() > 0.5 :
            self.chain_mine(player, depth - 1)  # recursive call

    def apply_surprises (self : SurpriseDeck, player : dict[str, int], pick : str) -> Player :
        self.history.append(pick)
        if pick == "mine":
            player["hp"] -= 10
            print("Mine. HP -10")
        elif pick == "medkit" :
            if player["hp"] != player["max_hp"] :
                old_health : int = player["hp"]
                player["hp"] = min(player["hp"] + 10, player["max_hp"])

                print("Medkit. HP +" + str(player["hp"] - old_health))
            else :
                print("Medkit. HP Maxed")
        elif pick == "fog" :
            print("Fog. nothing happens")
        elif pick == "chain mine" :
            self.chain_mine(player, 3)

        return player

def main() :
    # ===== Command-line args: --save-file picks the save file =====
    parser : ArgumentParser = ArgumentParser()
    parser.add_argument("--save-file", default = "surprises_save.json")
    args : Namespace = parser.parse_args()

    player : dict[str, int] = {"hp"     : 80,
                               "max_hp" : 100,
                               "attack" : 15}
    deck : SurpriseDeck = SurpriseDeck()

    try :
        deck.load(args.save_file)
    except FileNotFoundError :
        print("No save yet, starting fresh.")

    print("Surprises so far:", len(deck.history))

    choice : str = ""

    # ===== Interface (TUI): text menu loop =====
    while player["hp"] > 0 and choice != "4" :
        # FIXME: error-check the input
        #   -Ibrahim
        print("1) Step 2) History 3) Save 4) Quit")
        choice = input("Choose: ").strip()
        match choice :
            case "1" :
                pick = deck.pick()
                deck.apply_surprises(player, pick)
                print(player)
            case "2" :
                print(deck.history)
            case "3" :
                deck.save(args.save_file)
            case "4" :
                break
            case _ :
                print("Invalid choice, please type 1, 2, 3 or 4.")

    if player["hp"] <= 0 :
        print("You died!")

    deck.save(args.save_file)

# Demo (main.py can call main())
if __name__ == "__main__" :
    main()