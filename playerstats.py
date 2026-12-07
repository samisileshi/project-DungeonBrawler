# Written by Wilson Huang
from typing import Any

class Player :
    def __init__ (self : Player, username : str = "Player") -> None :
        self.username : str = username
        self.hp : int = 100
        self.maxhp : int = 100
        self.attack : int = 15
        self.defense : int = 5
        self.focus : int = 50
        self.coins : int = 0
        self.renown : int = 0
        self.escape_sigils : int = 0
        self.inventory : list[dict[str, Any]] = []
        self.equipment : dict[str, dict[str, Any]] = {"weapon" : None,
                                                      "armor"  : None}
        self.buffs : list[str] = []
        self.debuffs : list[str] = []
        self.doors_completed : int = 0
        self.enemies_defeated : int = 0
        self.bosses_defeated : int = 0
        self.minigames_won : int = 0
        self.revivals : int = 1

    def modify_hp (self : Player, amount : int) -> None :
        self.hp = max(0, min(self.maxhp, self.hp + amount)) # Caps the hp at max_hp and prevents it from dropping below 0
            
    def modify_focus (self : Player, amount : int) -> None :
        self.focus = max(0, self.focus + amount) # Update focus and prevent it from dropping below 0

    def equip_item (self : Player, slot : str, item : dict[str, Any]) -> None :
        if slot in self.equipment : # Only equip if the slot is open
            self.equipment[slot] = item

    def check_revival(self : Player) -> bool :
        if self.hp == 0 and self.revivals > 0 : # Checks if the player has died and has a revival
            self.revivals -= 1 # Use one revival
            self.hp = self.maxhp # Restore hp
            return True

        return False
    
    def complete_door(self : Player) -> None :
        self.doors_completed += 1

    def defeat_enemy(self : Player) -> None :
        self.enemies_defeated += 1

    def defeat_boss(self : Player) -> None :
        self.bosses_defeated += 1

    def win_minigame(self : Player) -> None :
        self.minigames_won += 1

    def display_stats(self : Player) -> None :
        print("==== " + self.username + "'s Stats ====")
        print("HP: " + str(self.hp) + "/" + str(self.maxhp))
        print("Attack: " + str(self.attack))
        print("Defense: " + str(self.defense))
        print("Focus: " + str(self.focus))
        print("Coins: " + str(self.coins))
        print("Renown: " + str(self.renown))
        print("Escape Sigils: " + str(self.escape_sigils))
        print("Inventory: " + str(len(self.inventory)) + " items")

        print("Equipment:")
        for slot, item in self.equipment.items() :
            print("\t" + slot + ": " + item["name"] if item else "Empty")

        print("Buffs: " + str(self.buffs))
        print("Debuffs: " + str(self.debuffs))
        print("Doors Completed: " + str(self.doors_completed))
        print("Bosses Defeated: " + str(self.bosses_defeated))
        print("Enemies Defeated: " + str(self.enemies_defeated))
        print("Minigames Won: " + str(self.minigames_won))
        print("Revivals: " + str(self.revivals), end = "", flush = True)