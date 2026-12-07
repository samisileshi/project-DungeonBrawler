# Written by Samuel Sileshi (Sami) - Milestone 3 sockets + concurrency for combat (F9-F12)
#
# WHAT THIS FILE DOES
#   Adds an online WORLD BOSS that every connected game shares:
#     - every fight a player wins or loses on their own machine chips damage off the same world boss
#     - whoever lands the final blow gets a big reward, then the boss comes back stronger
#     - the server also keeps a damage leaderboard and a short log of recent fights
#
#   SERVER SIDE (runs inside server.py, one thread per client):
#     HANDLERS["combat_report"] -> record one finished fight, hit the world boss, reply with its HP
#     HANDLERS["combat_status"] -> reply with the world boss, the top 5 damage dealers and recent fights
#   All shared data is changed under one threading.Lock, so two clients hitting the boss at the
#   same moment can never lose a hit or both claim the final blow.
#
#   CLIENT SIDE (used by combat.py / main.py):
#     connect("host:port")           -> join a server (the game keeps working offline if this fails)
#     report_fight(hero, enemy, won) -> send a fight result, apply a slayer reward, print the boss HP
#     show_board()                   -> print the online leaderboard
#
# WHAT IT ACCOMPLISHES
#   Two or more games running at the same time (different terminals or computers) fight one
#   shared enemy through the server and see each other on the same leaderboard.

import threading
from collections import deque

import client

# ---------------------------------------------------------------- server side ----

WORLD_BOSS_HP = 1500          # starting HP; each respawn adds 25%
SLAYER_RENOWN = 150           # reward for the final blow
SLAYER_COINS = 50

_lock = threading.Lock()      # guards everything below, because each client has its own thread
_world_boss = {"name" : "The Hollow King", "level" : 1, "hp" : WORLD_BOSS_HP, "max_hp" : WORLD_BOSS_HP}
_damage_board = {}            # player name -> total damage dealt to world bosses
_recent_fights = deque(maxlen = 8)  # newest fights; old ones fall off the front automatically

def _boss_snapshot () :
    return dict(_world_boss)

# One finished fight: add its damage to the board and the world boss, and check for the final blow.
def handle_combat_report (message) :
    name = str(message.get("player", "Unknown"))[:20]
    damage = max(0, int(message.get("damage", 0)))
    result = "beat" if message.get("won") else "lost to"

    with _lock :
        _damage_board[name] = _damage_board.get(name, 0) + damage
        _recent_fights.append(f"{name} {result} {message.get('enemy', 'an enemy')} ({damage} dmg)")
        _world_boss["hp"] -= damage
        slayer = _world_boss["hp"] <= 0

        # Final blow: announce it, then respawn the boss one level higher with 25% more HP.
        if slayer :
            _recent_fights.append(f"*** {name} slew {_world_boss['name']} (level {_world_boss['level']})! ***")
            _world_boss["level"] += 1
            _world_boss["max_hp"] = int(_world_boss["max_hp"] * 1.25)
            _world_boss["hp"] = _world_boss["max_hp"]

        return {"ok" : True, "slayer" : slayer, "world_boss" : _boss_snapshot()}

# Leaderboard request: top 5 damage dealers (highest first) plus the recent fight log.
def handle_combat_status (message) :
    with _lock :
        top = sorted(_damage_board.items(), key = lambda pair : pair[1], reverse = True)[:5]

        return {"ok" : True, "world_boss" : _boss_snapshot(), "top" : top, "recent" : list(_recent_fights)}

# server.py merges this into its own handler table.
HANDLERS = {"combat_report" : handle_combat_report,
            "combat_status" : handle_combat_status}

# ---------------------------------------------------------------- client side ----

online = None  # the client.GameClient once connected, otherwise None (offline play)

def connect (address) :
    global online
    online = client.connect(address)

    return online is not None

def _print_boss (boss) :
    print(f"[Online] {boss['name']} (level {boss['level']}): {boss['hp']}/{boss['max_hp']} HP")

# Send one finished fight to the server. Does nothing when playing offline.
def report_fight (hero, enemy, won) :
    if online is None :
        return

    reply = online.request({"type" : "combat_report", "player" : hero.name, "enemy" : enemy.name, "won" : won, "damage" : hero.damage_dealt})

    if not reply or not reply.get("ok") :
        print("[Online] The server did not answer; this fight was not counted online.")
        return

    if reply["slayer"] :
        hero.player.renown += SLAYER_RENOWN
        hero.player.coins += SLAYER_COINS
        print(f"[Online] {hero.name} landed the FINAL BLOW on the world boss! +{SLAYER_RENOWN} renown, +{SLAYER_COINS} coins")

    _print_boss(reply["world_boss"])

# Print the shared leaderboard (used by main.py's Online Board option and `python client.py`).
def show_board () :
    if online is None :
        print("You are playing offline. Start with --server HOST:PORT to join a server.")
        return

    reply = online.request({"type" : "combat_status"})

    if not reply or not reply.get("ok") :
        print("The server did not answer.")
        return

    print("==== Online World Boss ====")
    _print_boss(reply["world_boss"])
    print("Top damage:")

    for place, (name, damage) in enumerate(reply["top"], start = 1) :
        print(f"  {place}. {name} - {damage}")

    print("Recent fights:")

    for line in reply["recent"] or ["(none yet)"] :
        print("  " + line)
