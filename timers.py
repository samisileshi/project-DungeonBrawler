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

    dungeon_timer : Timer = Timer(1.0 / 6.0)
    print("Dungeon Timer: 10 s")
    sleep(5)
    print(dungeon_timer.is_finished_str())
    sleep(5)
    print(dungeon_timer.is_finished_str(), end = "", flush = True)
    sleep(1)

    clear_terminal()
    round_timer : Timer = Timer(1.0 / 6.0)
    print("Round Timer: 10 s")
    sleep(5)
    print(round_timer.is_finished_str())
    sleep(5)
    print(round_timer.is_finished_str(), end = "", flush = True)
    sleep(1)

    clear_terminal()
    combat_timer : Timer = Timer(1.0 / 6.0)
    print("Combat Timer: 10 s")
    sleep(5)
    print(combat_timer.is_finished_str())
    sleep(5)
    print(combat_timer.is_finished_str(), end = "", flush = True)