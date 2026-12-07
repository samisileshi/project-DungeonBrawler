# author: Obaidullah Ahmad
from random import random, choice
from argparse import ArgumentParser, Namespace
from json import load, dump

from playerstats import Player

surprises : list[str] = ["mine", "medkit", "fog", "chain mine"]


class SurpriseDeck :
    def __init__(self : SurpriseDeck) -> None :
        self.events : list[str] = surprises
        self.history : list[str] = []

    def pick(self : SurpriseDeck) -> str :
        return choice(self.events)

    def to_dict(self : SurpriseDeck) -> dict[str, list[WIP]] :
        return {"history" : self.history}

    def save (self : SurpriseDeck, filename : str) -> None :
        with open(filename, "w") as f:
            dump(self.to_dict(), f)

    def load (self : SurpriseDeck, filename : str) -> None :
        with open(filename, "r") as f:
            data : Any = load(f)
        self.history = data["history"]

    def chain_mine (self : SurpriseDeck, player : dict[str, int], depth : int) -> None :
        if depth == 0 :
            return

        player["hp"] -= 5
        print("Chain mine! HP -5")
        if 1.00 - random() > 0.5 :
            self.chain_mine(player, depth - 1)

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

# Demo
if __name__ == "__main__" :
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
    while player["hp"] > 0 and choice != "4" :
        # FIXME: error-check the input
        #   -Ibrahim
        print("1) Step 2) History 3) Save 4) Quit")
        choice = input("Choose: ")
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
                pass

    if player["hp"] <= 0 :
        print("You died!")

    deck.save(args.save_file)