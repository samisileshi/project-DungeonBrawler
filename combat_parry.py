# Written by Samuel Sileshi (Sami) - F10 Parry System
#
# WHAT THIS FILE DOES
#   Decides how well an attack is blocked:
#     timed_parry()  -> the HERO parries by pressing ENTER right after "NOW!" appears (reaction test)
#     enemy_parry()  -> an ENEMY parries by chance, using its parry_chance and the difficulty
#     mitigate()     -> turns a parry result ("perfect" / "normal" / "missed") into the damage that gets through
#
# WHAT IT ACCOMPLISHES
#   Gives the terminal fight a skill element: a perfect parry blocks everything and counterattacks,
#   a normal parry roughly halves the hit, a miss takes the full hit.
#
# WHAT TEAMMATES CAN CALL
#   timed_parry(difficulty) -> "perfect" | "normal" | "missed"   (e.g. for a trap or minigame reaction test)

import random
import sys
import time

# Seconds the hero has to react after "NOW!" (longer on rookie, shorter on dungeon master).
REACTION_WINDOWS = {"rookie"         : {"perfect" : 0.65, "normal" : 1.50},
                    "adventurer"     : {"perfect" : 0.50, "normal" : 1.15},
                    "dungeon master" : {"perfect" : 0.40, "normal" : 0.85}}

# Enemies parry less often on easy difficulties and more on hard ones.
ENEMY_PARRY_FACTOR = {"rookie" : 0.75, "adventurer" : 1.0, "dungeon master" : 1.25}

# Throw away keys pressed too early, so spamming ENTER before "NOW!" does not count.
def _flush_input () :
    if not sys.stdin.isatty() :
        return

    try :
        import msvcrt  # Windows

        while msvcrt.kbhit() :
            msvcrt.getwch()
    except ImportError :
        import termios  # macOS / Linux

        termios.tcflush(sys.stdin, termios.TCIFLUSH)

# Hero parry: wait a random moment, show "NOW!", and time how fast ENTER is pressed.
def timed_parry (difficulty = "adventurer") :
    window = REACTION_WINDOWS[difficulty]
    print("Get ready to parry...", end = "", flush = True)

    # The random wait (only when a real person is typing) stops players from guessing the timing.
    if sys.stdin.isatty() :
        time.sleep(random.uniform(0.8, 2.0))

    _flush_input()
    print("  NOW! (press ENTER)", end = "", flush = True)
    start = time.monotonic()
    input()
    reaction = time.monotonic() - start

    if reaction <= window["perfect"] :
        return "perfect"

    if reaction <= window["normal"] :
        return "normal"

    return "missed"

# Enemy parry: a simple percentage roll.
def enemy_parry (enemy, difficulty = "adventurer") :
    if random.randint(1, 100) > enemy.parry_chance * ENEMY_PARRY_FACTOR[difficulty] :
        return "missed"

    return "perfect" if random.randint(1, 100) <= 20 else "normal"

# Damage that gets through a parry: perfect blocks all, normal blocks 35-65%, missed blocks nothing.
def mitigate (damage, result) :
    if result == "perfect" :
        return 0

    if result == "normal" :
        return int(damage * random.uniform(0.35, 0.65))

    return damage
