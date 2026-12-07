# Written by Youssouf Tive Madi

from typing import Any
from threading import Lock

from playerstats import Player
from event_log import EventLog

# The chest class using pieces from the old make_chest metho
class Chest :
    def __init__(self : Chest) -> None :
        # FIXME: make `chest_loot` a class attribute, not an instance attribute.
        #   -Ibrahim
        self.chest_loot : list[dict[str, Any]] = [{"name"   : "Health Potion",
                                                   "type"   : "health",
                                                   "amount" : 30},

                                                  {"name"   : "New Sword",
                                                   "type"   : "attack",
                                                   "amount" : 5},

                                                  {"name"   : "New Shield",
                                                   "type"   : "defense",
                                                   "amount" : 5}]
        self.loot : str = None
        self.buffs : list[str] = ["+10 damage buff", "+10 health buff", "+10 shield buff"]
        self.buff : str = None
        # FIXME: if `self.opened_by` is None, then you can use it as a boolean, replacing `self.opened`.
        #   -Ibrahim
        self.opened : bool = False
        self.opened_by : str = None
        # FIXME: do 'with Lock()' instead of creating a lock variable.
        #   -Ibrahim
        self.restrict : lock = Lock()

    # Greedy algorithm to recommend the best choice to the player, is o(n) because it depends on the n rewards in the chest
    def recommend_reward (self : Chest, player : Player) -> dict[str, Any] :
        best_reward : dict[str, Any] = None
        highest_value : int = -1

        for reward in self.chest_loot :
            if reward["type"] == "health" :
                # recommended if it wont oveheal the player
                missing_hp : int = player.maxhp - player.hp
                value : int = min(reward["amount"], missing_hp)
            elif reward["type"] == "attack" :
                # if the player's attack is low
                attack : int = player.attack
                value : int = reward["amount"] / (attack + 1)
            elif reward["type"] == "defense" :
                # if the player's defence is low
                defense : int = player.defense
                value : int = reward["amount"] / (defense + 1)
            else :
                value : int = 0

            if value > highest_value :
                highest_value = value
                best_reward = reward

        return best_reward

    def give_reward (self : Chest, player : Player, reward : dict[str, Any]) -> None :
        if reward["type"] == "health" :
            player.modify_hp(reward["amount"])
        elif reward["type"] == "attack" :
            player.attack += reward["amount"]
        elif reward["type"] == "defense" :
            player.defense += reward["amount"]

        # adds the reward to the player's inventory.
        player.inventory.append(reward["name"])
        self.loot = reward["name"]

    def show_rewards (self : Chest, player : Player) -> None :
        suggested : dict[str, Any] = self.recommend_reward(player)

        print("Chest Found!\nChoose one of the following rewards:", end = "", flush = True)

        for number, reward in enumerate(self.chest_loot[1:]) :
            print(f"\n{number + 1}. {reward["name"]} (+{reward["amount"]})", end = "", flush = True)

            if reward is suggested :
                print("\t(Recommended)", end = "", flush = True)

    def access_chest (self : Chest, player : Player, choice : int = None, game_log : EventLog = None) -> str :
        with self.restrict :
            if self.opened :
                return f"{self.opened_by} already opened the chest"

            # the player now has to select a chest
            if not choice :
                self.show_rewards(player)
                return "Choose a reward (1 - 3)"

            if not 1 <= choice <= 3 :
                return "Invalid choice! Choose a reward from (1 - 3)."

            final_reward : dict[str, Any] = self.chest_loot[choice - 1]

            # adds the reward
            self.give_reward(player, final_reward)
            self.opened = True
            self.opened_by = player.username

            res : str = f"{player.username} claimed {final_reward["name"]} from the chest!"

            if game_log :
                game_log.add_event("chest", res)

            return res

    def to_dict(self : Chest) -> dict[str, Any] :
        return {"chest_loot" : self.chest_loot,
                "loot"       : self.loot,
                "buffs"      : self.buffs,
                "buff"       : self.buff,
                "opened"     : self.opened,
                "opened_by"  : self.opened_by}

    @classmethod
    def from_dict (cls : type[Chest], data : dict[str, Any]) -> Chest :
        chest : Chest = cls()

        chest.chest_loot = data.get("chest_loot", chest.chest_loot)
        chest.loot = data.get("loot")
        chest.buffs = data.get("buffs", chest.buffs)
        chest.buff = data.get("buff")
        chest.opened = data["opened"]
        chest.opened_by = data["opened_by"]

        return chest