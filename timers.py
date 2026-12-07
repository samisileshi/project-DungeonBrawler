# Ibrahim Mian
# Wed, Nov 4, 2026
# 1.0

from time import sleep, time
from os import system, name

clear_terminal : function = lambda : system("clear" if name != "nt" else "cls")

class Timer :
    def __init__ (self : Timer, duration: float = 5.0) -> None :
        self.start : float = time() / 60.0
        self.duration : float = duration

    def is_finished(self : Timer) -> bool :
        return time() / 60.0 - self.start >= self.duration

    def is_finished_str(self : Timer) -> str :
        return "Timer is" + (" " if self.is_finished() else " not ") + "finished."

if __name__ == "__main__" :
    clear_terminal()
    print("TIMERS DEMO:\n")

    dungeon_timer : Timer = Timer(1.0 / 12.0)
    print("Dungeon Timer: 5s", end = "", flush = True)
    print("\n" + dungeon_timer.is_finished_str(), end = "", flush = True)
    sleep(5)
    print("\n" + dungeon_timer.is_finished_str(), end = "", flush = True)
    sleep(5)

    clear_terminal()
    round_timer : Timer = Timer(1.0 / 12.0)
    print("Round Timer: 5s", end = "", flush = True)
    print("\n" + round_timer.is_finished_str(), end = "", flush = True)
    sleep(5)
    print("\n" + round_timer.is_finished_str(), end = "", flush = True)
    sleep(5)

    clear_terminal()
    combat_timer : Timer = Timer(1.0 / 12.0)
    print("Combat Timer: 5s", end = "", flush = True)
    print("\n" + combat_timer.is_finished_str(), end = "", flush = True)
    sleep(5)
    print("\n" + combat_timer.is_finished_str(), end = "", flush = True)