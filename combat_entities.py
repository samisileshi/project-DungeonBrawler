# Written by Samuel Sileshi (Sami) - F9 Core Combat, F11 Enemies and Elite Enemies, F12 Boss System
#
# WHAT THIS FILE DOES
#   Holds every "thing that fights" in a combat room, using one small class family (OOP):
#     Fighter -> shared HP / damage / burn logic for everybody
#     Hero    -> wraps the team's `Player` so combat uses (and writes back) their real stats
#     Enemy   -> a monster built from `combat_enemies.json`
#     Boss    -> an Enemy that enrages once at half health
#   It also reads the enemy templates from `combat_enemies.json` (file I/O) and builds scaled enemies.
#
# WHAT IT ACCOMPLISHES
#   Combat never keeps its own copy of the player: it reads Wilson's `Player` before a fight and writes HP / focus back
#   after it, and potions come straight out of the player's inventory.
#
# WHAT TEAMMATES CAN CALL
#   `create_enemy(enemy_type, round_number, difficulty)` -> `Enemy` or `Boss`, ready to fight
#   `Hero(player)`                                       -> combat wrapper around a `Player`

from typing import Any
from random import choice
from json import load
from os.path import abspath, dirname, join

from playerstats import Player

# How hard each difficulty makes enemies (multiplies their HP / attack / defense).
DIFFICULTY_MULTIPLIERS : dict[str, float] = {"rookie"         : 0.85,
                                             "adventurer"     : 1.00,
                                             "dungeon master" : 1.20}

MAX_FOCUS : int = 50    # focus regained by attacking never goes above this
BURN_DAMAGE : int = 6   # damage a burning fighter takes at the start of each of its turns

# Base class: anything with HP that can hit and be hit.
class Fighter :
    def __init__ (self : Fighter , name : str, max_hp : int, attack : int, defense : int) -> None :
        self.name : str = name
        self.max_hp : int = max_hp
        self.hp : int = max_hp
        self.attack : int = attack
        self.defense : int = defense
        self.burn_turns : int = 0

    @property
    def alive(self : Fighter) -> None :
        return self.hp > 0

    # Lose up to `amount` HP and return how much was really lost (never below 0).
    def take_damage (self : Fighter, amount : int) -> int :
        lost : int = min(self.hp, max(0, amount))
        self.hp -= lost

        return lost

    # Gain up to `amount` HP and return how much was really healed (never above max).
    def heal (self : Fighter, amount : int) -> int :
        gained : int = min(self.max_hp - self.hp, max(0, amount))
        self.hp += gained

        return gained

    # Burn hurts at the start of the fighter's turn and wears off after a few turns.
    def tick_burn(self : Fighter) -> str :
        if self.burn_turns <= 0 :
            return None

        self.burn_turns -= 1

        return f"{self.name} burns for {self.take_damage(BURN_DAMAGE)} damage."

# The player's side of a fight. Reads Wilson's Player in, writes the results back with sync().
class Hero (Fighter) :
    SPECIAL_COST : int = 15   # focus needed for a special attack
    SPECIAL_BONUS : int = 13  # special hits this much harder than a normal attack

    def __init__ (self : Hero, player : Player) -> None :
        # player.attack / player.defense already include equipped gear (inventory.py adds it).
        super().__init__(player.username, player.maxhp, player.attack, player.defense)
        self.player = player
        self.hp : int = player.hp
        self.focus : int = player.focus
        self.damage_dealt : int = 0  # used to split boss rewards fairly in co-op fights

    # Healing items in the player's real inventory (items.json type "healing").
    def potions(self : Hero) -> list[dict[str, Any]] :
        return [item for item in self.player.inventory if item.get("type") == "healing"]

    # Drink the first healing item: it is removed from the inventory and heals its "value".
    def drink_potion(self : Hero) -> int :
        potion : dict[str, Any] = self.potions()[0]
        self.player.inventory.remove(potion)

        return self.heal(potion["value"])

    def gain_focus (self : Hero, amount : int) -> None :
        self.focus = max(self.focus, min(MAX_FOCUS, self.focus + amount))

    # Copy the combat results back onto the team's Player object.
    def sync(self : Hero) -> None :
        self.player.hp = self.hp
        self.player.focus = self.focus

class Enemy (Fighter) :
    def __init__ (self : Enemy, name : str, max_hp : int, attack : int, defense : int, parry_chance : float,
                  special_chance : float, reward, enemy_type : str = "normal", skill : str = "power strike") -> None :
        super().__init__(name, max_hp, attack, defense)
        self.parry_chance : float = parry_chance      # % chance to block part of a hero's hit
        self.special_chance : float = special_chance  # % chance to use its skill instead of a basic strike
        self.reward = reward                  # renown given when it is beaten
        self.enemy_type : str = enemy_type
        self.skill : str = skill

    # Called at the start of the enemy's turn; only the Boss does anything here.
    def before_turn(self : Enemy) -> None :
        return None

# F12: a boss fights like an enemy but enrages once when it drops to half health.
class Boss (Enemy) :
    def __init__ (self : Boss, *args, **kwargs) -> None :
        super().__init__(*args, enemy_type = "boss", skill = "crushing boss strike", **kwargs)
        self.enraged : bool = False

    def before_turn(self : Boss) -> str :
        if not self.enraged and self.hp <= self.max_hp // 2 :
            self.enraged = True
            self.attack = int(self.attack * 1.25)
            self.special_chance += 15

            return f"{self.name} ENRAGES! Its attacks grow stronger."

        return None

# File I/O: enemy stats live in combat_enemies.json so they can be tuned without touching code.
def load_enemy_templates (path : str = None) -> dict[str, list[dict[str, Any]]] :
    path = path or join(dirname(abspath(__file__)), "combat_enemies.json")

    with open(path, encoding = "utf-8") as file :
        return load(file)

ENEMY_TEMPLATES : dict[str, list[dict[str, Any]]] = load_enemy_templates()

# F11: pick a random enemy of the given type and scale it by difficulty and round (+8% per round).
def create_enemy (enemy_type : str = "normal", round_number : int = 1, difficulty : str = "adventurer") -> Enemy :
    template : dict[str, Any] = choice(ENEMY_TEMPLATES[enemy_type])
    scale : float = DIFFICULTY_MULTIPLIERS[difficulty] * (1 + 0.08 * (round_number - 1))
    enemy_class : type = Boss if enemy_type == "boss" else Enemy
    extra : dict[str, str] = {} if enemy_type == "boss" else {"enemy_type" : enemy_type}

    return enemy_class(template["name"], max(1, int(template["health"] * scale)),
                       max(1, int(template["attack"] * scale)), int(template["defense"] * scale),
                       template["parry_chance"], template["special_chance"], template["reward"], **extra)