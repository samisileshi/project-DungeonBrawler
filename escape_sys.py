# Written by Youssouf Tive Madi

from random import random

from playerstats import Player

# For this file I'll change it from escape to score because it should be the player class that handles the score
#   For the score I'll make it a class where that determines the score and if a player can escape
class EscapeSystem :
    def __init__ (self : EscapeSystem, escape_chance : float = 0.9, doors_needed : int = 5) -> None :
        # The probability that the door if an escape door
        self.escape_chance : float = escape_chance

        # How many doors are needed to escape the dungeon.
        self.doors_needed : int = doors_needed

    # FIXME: this method is redundant and doesn't even need the EscapeSystem class, just import score.py
    #   -Ibrahim
    def give_score (self : EscapeSystem, player : Player, amount : int) -> None :
        player.score += amount

        # One sigil for every 200 score.
        player.sigils = player.score // 200

    def roll_escape_door (self : EscapeSystem, player : Player) -> str :
        if player.doors_completed < self.doors_needed :
            return "Requires 5 completed doors."

        # gives every players a 10% chance to find an escape door.
        if 1.00 - random() >= self.escape_chance :
            return "Escape door found!"

        return "No escape door found."