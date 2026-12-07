# Written by Samuel Sileshi (Sami) - F9 Core Combat, F10 Parry, F11 Enemies / Elites, F12 Boss System
#
# WHAT THIS FILE DOES
#   Runs one terminal fight behind a door, from the first hit to the rewards:
#     - turn order is a QUEUE (`deque`): heroes and the enemy take turns until one side falls
#     - the hero picks Attack / Special / Potion / Inspect, or "Auto", which uses a GREEDY choice
#     - the enemy also plays greedily: it always hits the hero with the lowest HP
#     - bosses can pull the second player into a co-op fight (chosen by a small recursive function)
#     - the room has a time limit, using Ibrahim's `Timer`
#     - winners get renown + coins, and the door is marked completed using Youssouf's `Door` fields
#     - when online (`main.py --server`), the fight's damage is also sent to the shared world boss (`combat_net.py`)
#
# WHAT IT ACCOMPLISHES
#   Opening a door on the map now means beating what is behind it. Winning counts towards the doors needed for the
#   escape door (`escape_sys.py`), and every stat change lands on the real `Player` objects, so
#   Stats / Inventory / Shop all see the result.
#
# WHAT TEAMMATES CAN CALL
#   `fight_door(player, door, partner, round_number, difficulty)` -> True if the room was cleared
#   `random_door_type(round_number)`                              -> "Combat", "Elite" or "Boss" for a new Door
#   `greedy_action(hero, enemy)`                                  -> best move right now (e.g. for an AI player)
#
# RUN ON ITS OWN (practice fight):
#   `python combat.py --enemy boss --round 3 --difficulty rookie --coop`

from collections import deque
from random import random, randint, seed
from argparse import ArgumentParser, Namespace

from playerstats import Player
from combat_entities import Fighter, Hero, Enemy, create_enemy
from combat_parry import timed_parry, enemy_parry, mitigate
from combat_net import combat_connect
from door import Door
from timers import Timer

# How long a combat room lasts before the hero is pushed out (seconds).
ROOM_SECONDS : dict[str, int] = {"rookie"         : 150,
                                 "adventurer"     : 120,
                                 "dungeon master" : 90}

# Bonus coins on top of the base 12-22 for tougher enemies.
COIN_BONUS : dict[str, int] = {"normal" : 0,
                               "elite"  : 15,
                               "boss"   : 40}

# Pick what kind of door a freshly opened door is. Bosses only show up from round 3 on.
def random_door_type (round_number : int = 1) -> str :
    roll : float = 1.00 - random()

    if round_number >= 3 and roll >= 0.90 :
        return "Boss"

    if round_number >= 2 and roll >= 0.65 :
        return "Elite"

    return "Combat"

# Turn the team's `door_type` text ("Combat", "Elite", "Boss", ...) into an enemy category.
def enemy_type_for (door : Door) -> str :
    if "boss" in door.door_type :
        return "boss"

    return "elite" if "elite" in door.door_type else "normal"

# Recursion: the entrant (index 0) always fights the boss, every other hero joins on a coin flip.
def pick_boss_team (heroes : list[Hero], index : int = 0) -> list[Hero] :
    if index >= len(heroes) :
        return []

    joins : bool = index == 0 or 1.00 - random() >= 0.5

    return ([heroes[index]] if joins else []) + pick_boss_team(heroes, index + 1)

# GREEDY: take the move that is best *right now* without planning ahead.
#   1. if a hit can finish the enemy this turn, take the kill
#   2. if the enemy's strongest hit could knock us out, drink a potion
#   3. otherwise deal the most damage possible (special if we have the focus)
def greedy_action (hero : Hero, enemy : Enemy) -> str :
    attack_damage : int = max(0, hero.attack - enemy.defense)
    special_damage : int = max(0, hero.attack + Hero.SPECIAL_BONUS - enemy.defense)
    can_special : bool = hero.focus >= Hero.SPECIAL_COST

    if attack_damage >= enemy.hp :
        return "attack"

    if can_special and special_damage >= enemy.hp :
        return "special"

    worst_hit : int = int((enemy.attack + 2) * 1.5) - hero.defense

    if hero.potions() and hero.hp <= worst_hit and hero.hp < hero.max_hp :
        return "potion"

    return "special" if can_special else "attack"

# Ask the hero what to do. Invalid choices and Inspect do not use up the turn.
def choose_action (hero : Hero, enemy : Enemy) -> str :
    actions : list[str] = ["attack", "special", "potion", "inspect", "auto"]

    while True :
        print(f"\n{hero.name}'s move - [1] Attack  [2] Special ({Hero.SPECIAL_COST} focus)  "
              f"[3] Potion ({len(hero.potions())} left)  [4] Inspect  [5] Auto (greedy)")
        action : str = actions[int(input("> ").strip()) - 1]

        if action == "auto" :
            action = greedy_action(hero, enemy)
            print(f"Auto picks: {action}")

        if not action :
            print("Invalid choice.")
        elif action == "inspect" :
            print(f"{enemy.name} [{enemy.enemy_type}] - HP {enemy.hp}/{enemy.max_hp}, ATK {enemy.attack}, "
                  f"DEF {enemy.defense}, parry {enemy.parry_chance}%, burning for {enemy.burn_turns} turn(s)")
        elif action == "special" and hero.focus < Hero.SPECIAL_COST :
            print("Not enough focus.")
        elif action == "potion" and not hero.potions() :
            print("You have no healing potions.")
        elif action == "potion" and hero.hp >= hero.max_hp :
            print("Your HP is already full.")
        else :
            return action

# One hero turn: drink a potion, or attack (the enemy may parry by chance).
def hero_turn (hero : Hero, enemy : Enemy, difficulty : str) -> None :
    action : str = choose_action(hero, enemy)

    if action == "potion" :
        print(f"{hero.name} drinks a potion and heals {hero.drink_potion()} HP.")
        return

    # Special costs focus and hits harder; a normal attack builds focus back up.
    if action == "special" :
        hero.focus -= Hero.SPECIAL_COST
        damage : int = hero.attack + Hero.SPECIAL_BONUS + randint(-4, 4)
    else :
        hero.gain_focus(5)
        damage : int = hero.attack + randint(-2, 2)

    parry : str = enemy_parry(enemy, difficulty)
    dealt : int = enemy.take_damage(max(0, mitigate(damage, parry) - enemy.defense))
    hero.damage_dealt += dealt
    print(f"{hero.name} uses {action} for {dealt} damage."
        + ("" if parry == "missed" else f" ({enemy.name} {parry} parry)"))

    # Specials that land have a 25% chance to set the enemy on fire for 2 turns.
    if action == "special" and dealt and 1.00 - random() >= 0.75 :
        enemy.burn_turns : int = 2
        print(f"{enemy.name} is burning!")

# One enemy turn: greedily target the weakest hero, telegraph the attack, and let them parry.
def enemy_turn (enemy : Enemy, heroes : list[Hero], difficulty : str) -> None :
    rage : str = enemy.before_turn()

    if rage :
        print(rage)

    target : Hero = min((hero for hero in heroes if hero.alive), key = lambda hero : hero.hp)
    basic : int = enemy.attack + randint(-2, 2)
    skill : int = int(basic * 1.5)

    # Greedy skill use: always use the skill if only the skill would knock the target out.
    use_skill : bool = (1.00 - random() <= enemy.special_chance
                        or basic - target.defense < target.hp <= skill - target.defense)
    damage : int = skill if use_skill else basic
    print(f"\n{enemy.name} prepares {enemy.skill if use_skill else "a basic strike"} against {target.name}!")

    parry : str = timed_parry(difficulty)
    taken : int = target.take_damage(max(0, mitigate(damage, parry) - target.defense))
    print(f"\n{target.name}: {parry} parry, takes {taken} damage.")

    # A perfect parry also counterattacks and gives focus back.
    if parry == "perfect" :
        counter : int = enemy.take_damage(5)
        target.damage_dealt += counter
        target.gain_focus(5)
        print(f"Perfect parry counterattack: {counter} damage, +5 focus!")

    if not target.alive :
        print(f"{target.name} has fallen!")

# Split the enemy's renown and coins by damage dealt, then mark the door as completed.
def give_rewards (enemy : Enemy, team : list[Hero], entrant : Hero, door : Door) -> None :
    coins : int = randint(12, 22) + COIN_BONUS[enemy.enemy_type]
    total_damage : int = sum(hero.damage_dealt for hero in team) or 1

    for hero in team :
        share : int = hero.damage_dealt / total_damage if len(team) > 1 else 1
        hero.player.renown += round(enemy.reward * share)
        hero.player.coins += round(coins * share)
        hero.player.defeat_enemy()

        if enemy.enemy_type == "boss" :
            hero.player.defeat_boss()

        print(f"{hero.name} earns {round(enemy.reward * share)} renown and {round(coins * share)} coins.")

    # The door's own score only goes to the player who opened it, and only once.
    if door :
        if not door.reward_given :
            entrant.player.renown += door.score_reward
            door.reward_given = True
            print(f"{entrant.name} clears {door.name} for +{door.score_reward} renown!")

        door.completed = True
        door.completed_by = entrant.name

    entrant.player.complete_door()

# Write HP / focus back to the team's Player. A knocked-out player uses a revival if they have one.
def finish_hero (hero : Hero) -> None :
    hero.sync()

    if hero.player.hp > 0 :
        return

    if hero.player.check_revival() :
        print(f"{hero.name} uses a revival and is back at full HP!")
    else :
        hero.player.hp = 1
        print(f"{hero.name} crawls out of the room with 1 HP.")

# MAIN ENTRY POINT for the team: fight whatever is behind `door`.
#   player       - the playerstats.Player who opened the door
#   door         - a door.Door (its door_type picks normal / elite / boss); may be None for a practice fight
#   partner      - the other playerstats.Player; only used if a boss pulls them into a co-op fight
#   round_number - game.round, makes enemies 8% stronger each round
#   difficulty   - "rookie", "adventurer" or "dungeon master"
#   Returns True if the room was cleared, False if the hero lost or ran out of time.
def fight_door (player : Player, door : Door = None, partner : Player = None, round_number : int = 1,
                difficulty : str = "adventurer") -> bool :
    if door and door.completed :
        print(f"{door.name} was already cleared by {door.completed_by}.")
        return True

    enemy_type : str = enemy_type_for(door)
    enemy : Enemy = create_enemy(enemy_type, round_number, difficulty)
    entrant : Hero = Hero(player)
    team : list[Hero] = [entrant]

    # F12 Boss Fate: a boss may drag the other player in; the boss gets 60% more HP for co-op.
    if enemy_type == "boss" and partner :
        team : list[Hero] = pick_boss_team([entrant, Hero(partner)])

        if len(team) > 1 :
            enemy.max_hp = enemy.hp = int(enemy.max_hp * 1.6)
            print(f"\nBOSS FATE: {partner.username} is pulled into the fight! Co-op battle!")

    print(f"\n==== {door.name if door else "Practice Room"}: {enemy.name} [{enemy_type}] ====")
    print(f"You have {ROOM_SECONDS[difficulty]} seconds to clear this room.")

    # Data structure: a queue of fighters. Pop the front, let them act, put them at the back.
    turn_queue : deque[Fighter] = deque(team + [enemy])
    timer : Timer = Timer(ROOM_SECONDS[difficulty] / 60)  # Ibrahim's Timer works in minutes
    won : bool = False

    while True :
        if timer.is_finished() :
            print("\nThe room's timer ran out! You are pushed back out.")
            break

        fighter : Fighter = turn_queue.popleft()

        if not fighter.alive :
            continue  # knocked-out heroes leave the queue for good

        burn : str = fighter.tick_burn()

        if burn :
            print(burn)

        if fighter.alive :
            if fighter is enemy :
                enemy_turn(enemy, team, difficulty)
            else :
                print(f"\n{" | ".join(f"{hero.name} {hero.hp}/{hero.max_hp} HP, {hero.focus} focus" for hero in team)}"
                      f" || {enemy.name} {enemy.hp}/{enemy.max_hp} HP")
                hero_turn(fighter, enemy, difficulty)

            turn_queue.append(fighter)

        if not enemy.alive :
            print(f"\n{enemy.name} is defeated!")
            give_rewards(enemy, team, entrant, door)
            won = True
            break

        if not any(hero.alive for hero in team) :
            print("\nYour party has been defeated.")
            break

    # The door remembers who failed it (Youssouf's Door.failed_by); it stays open to try again.
    if not won and door and player.username not in door.failed_by :
        door.failed_by.append(player.username)

    # Online (only if main.py was started with --server): every hero's damage also hits the shared world boss.
    for hero in team :
        report_fight(hero, enemy, won)
        finish_hero(hero)

    return won

# Command-line args: run a practice fight without starting the whole game.
if __name__ == "__main__" :
    parser : ArgumentParser = ArgumentParser(description = "Sami's combat practice room")
    parser.add_argument("--enemy", choices = ["normal", "elite", "boss"], default = "normal",
                        help = "What is behind the door.")
    parser.add_argument("--round", type = int, default = 1, help = "Game round (enemies get 8%% stronger each round).")
    parser.add_argument("--difficulty", choices = list(ROOM_SECONDS), default = "adventurer")
    parser.add_argument("--coop", action = "store_true", help = "Add Player 2 so a boss can pull them in.")
    parser.add_argument("--seed", type = int, help = "Fix the random numbers to replay the same fight.")
    parser.add_argument("--server", help = "HOST:PORT of server.py, to hit the online world boss too.")
    args : Namespace = parser.parse_args()

    if args.server :
        combat_connect(args.server)

    seed(args.seed)
    hero : Hero = Player("Player 1")
    partner : Hero = Player("Player 2")
    hero.inventory = [{"name"   : "Healing Potion",
                       "type"   : "healing",
                       "rarity" : "Common",
                       "price"  : 20,
                       "value"  : 30}] * 2

    result : bool = fight_door(hero, Door("Practice Door", args.enemy.title()), partner if args.coop else None, args.round, args.difficulty)
    print("\nRESULT:", "Victory" if result else "Defeat")
    hero.display_stats()