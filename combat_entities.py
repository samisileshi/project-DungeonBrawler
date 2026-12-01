# Written by Samuel Sileshi (Sami) - F9 Core Combat, F11 Enemies and Elite Enemies, F12 Boss System
#
# WHAT THIS FILE DOES
#   Holds every "thing that fights" in a combat room, using one small class family (OOP):
#     Fighter -> shared HP / damage / burn logic for everybody
#     Hero    -> wraps the team's playerstats.Player so combat uses (and writes back) their real stats
#     Enemy   -> a monster built from combat_enemies.json
#     Boss    -> an Enemy that enrages once at half health
#   It also reads the enemy templates from combat_enemies.json (file I/O) and builds scaled enemies.
#
# WHAT IT ACCOMPLISHES
#   Combat never keeps its own copy of the player: it reads Wilson's Player before a fight and
#   writes HP / focus back after it, and potions come straight out of the player's inventory.
#
# WHAT TEAMMATES CAN CALL
#   create_enemy(enemy_type, round_number, difficulty) -> Enemy or Boss, ready to fight
#   Hero(player)                                       -> combat wrapper around a playerstats.Player

import json
import os
import random

# How hard each difficulty makes enemies (multiplies their HP / attack / defense).
DIFFICULTY_MULTIPLIERS = {"rookie"         : 0.85,
                          "adventurer"     : 1.00,
                          "dungeon master" : 1.20}

MAX_FOCUS = 50    # focus regained by attacking never goes above this
BURN_DAMAGE = 6   # damage a burning fighter takes at the start of each of its turns

# Base class: anything with HP that can hit and be hit.
class Fighter :
    def __init__ (self, name, max_hp, attack, defense) :
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.attack = attack
        self.defense = defense
        self.burn_turns = 0

    @property
    def alive (self) :
        return self.hp > 0

    # Lose up to `amount` HP and return how much was really lost (never below 0).
    def take_damage (self, amount) :
        lost = min(self.hp, max(0, int(amount)))
        self.hp -= lost

        return lost

    # Gain up to `amount` HP and return how much was really healed (never above max).
    def heal (self, amount) :
        gained = min(self.max_hp - self.hp, max(0, int(amount)))
        self.hp += gained

        return gained

    # Burn hurts at the start of the fighter's turn and wears off after a few turns.
    def tick_burn (self) :
        if self.burn_turns <= 0 :
            return None

        self.burn_turns -= 1

        return f"{self.name} burns for {self.take_damage(BURN_DAMAGE)} damage."

# The player's side of a fight. Reads Wilson's Player in, writes the results back with sync().
class Hero (Fighter) :
    SPECIAL_COST = 15   # focus needed for a special attack
    SPECIAL_BONUS = 13  # special hits this much harder than a normal attack

    def __init__ (self, player) :
        # player.attack / player.defense already include equipped gear (inventory.py adds it).
        super().__init__(player.username, player.maxhp, player.attack, player.defense)
        self.player = player
        self.hp = player.hp
        self.focus = player.focus
        self.damage_dealt = 0  # used to split boss rewards fairly in co-op fights

    # Healing items in the player's real inventory (items.json type "healing").
    def potions (self) :
        return [item for item in self.player.inventory if item.get("type") == "healing"]

    # Drink the first healing item: it is removed from the inventory and heals its "value".
    def drink_potion (self) :
        potion = self.potions()[0]
        self.player.inventory.remove(potion)

        return self.heal(potion["value"])

    def gain_focus (self, amount) :
        self.focus = max(self.focus, min(MAX_FOCUS, self.focus + amount))

    # Copy the combat results back onto the team's Player object.
    def sync (self) :
        self.player.hp = self.hp
        self.player.focus = self.focus

class Enemy (Fighter) :
    def __init__ (self, name, max_hp, attack, defense, parry_chance, special_chance, reward, enemy_type = "normal", skill = "power strike") :
        super().__init__(name, max_hp, attack, defense)
        self.parry_chance = parry_chance      # % chance to block part of a hero's hit
        self.special_chance = special_chance  # % chance to use its skill instead of a basic strike
        self.reward = reward                  # renown given when it is beaten
        self.enemy_type = enemy_type
        self.skill = skill

    # Called at the start of the enemy's turn; only the Boss does anything here.
    def before_turn (self) :
        return None

# F12: a boss fights like an enemy but enrages once when it drops to half health.
class Boss (Enemy) :
    def __init__ (self, *args, **kwargs) :
        super().__init__(*args, enemy_type = "boss", skill = "crushing boss strike", **kwargs)
        self.enraged = False

    def before_turn (self) :
        if not self.enraged and self.hp <= self.max_hp // 2 :
            self.enraged = True
            self.attack = int(self.attack * 1.25)
            self.special_chance += 15

            return f"{self.name} ENRAGES! Its attacks grow stronger."

        return None

# File I/O: enemy stats live in combat_enemies.json so they can be tuned without touching code.
def load_enemy_templates (path = None) :
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "combat_enemies.json")

    with open(path, encoding = "utf-8") as file :
        return json.load(file)

ENEMY_TEMPLATES = load_enemy_templates()

# F11: pick a random enemy of the given type and scale it by difficulty and round (+8% per round).
def create_enemy (enemy_type = "normal", round_number = 1, difficulty = "adventurer") :
    template = random.choice(ENEMY_TEMPLATES[enemy_type])
    scale = DIFFICULTY_MULTIPLIERS[difficulty] * (1 + 0.08 * (round_number - 1))
    enemy_class = Boss if enemy_type == "boss" else Enemy
    extra = {} if enemy_type == "boss" else {"enemy_type" : enemy_type}

    return enemy_class(template["name"], max(1, int(template["health"] * scale)), max(1, int(template["attack"] * scale)),
                       int(template["defense"] * scale), template["parry_chance"], template["special_chance"], template["reward"], **extra)
