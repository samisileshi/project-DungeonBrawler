#Written by Youssouf Tive Madi

import threading 
#The chest class using pieces from the old make_chest metho
class Chest:
    def __init__(self):
        self.chest_loot = [
            {
                "name": "Health Potion",
                "type": "health",
                "amount": 30
            },
            {
                "name": "New Sword",
                "type": "attack",
                "amount": 5
            },
            {
                "name": "New Shield",
                "type": "defense",
                "amount": 5
            }
        ]
        self.loot = None
        self.buffs = ["+10 damage buff", "+10 health buff", "+10 shield buff"]
        self.buff = None
        self.opened = False
        self.opened_by = None
        self.restrict = threading.Lock()

    #Greedy algorithm to recommend the best choice to the player, is o(n) because it depends on the n rewards in the chest 
    def recommend_reward(self, player):
        best_reward = None
        highest_value = -1

        for reward in self.chest_loot:
            if reward["type"] == "health":
                #recommended if it wont oveheal the player
                
                missing_hp = player.maxhp - player.hp
                value = min(reward["amount"], missing_hp)

            elif reward["type"] == "attack":
                #if the player's attack is low
                attack = player.attack
                value = reward["amount"] / (attack + 1)

            elif reward["type"] == "defense":
                #if the player's defence is low
                defense = player.defense
                value = reward["amount"] / (defense + 1)

            else:
                value = 0

            if value > highest_value:
                highest_value = value
                best_reward = reward

        return best_reward


def give_reward(self, player, reward):
    if reward["type"] == "health":
        player.modify_hp(reward["amount"])

    elif reward["type"] == "attack":
        player.attack += reward["amount"]

    elif reward["type"] == "defense":
        player.defense += reward["amount"]

    #adds the reward to the player's inventory.
    player.inventory.append(reward["name"])
    self.loot = reward["name"]


    def show_rewards(self, player):
        suggested = self.recommend_reward(player)

        print("\nChest Found!")
        print("Choose one of the following rewards:")

        for number, reward in enumerate(self.chest_loot, start=1):
            print(f"{number}. {reward['name']} (+{reward['amount']})")

            if reward == suggested:
                print("     (Recommended)")


    def give_reward(self, player, reward):
        #adds to the players stats
        if reward["type"] == "health":
            player.modify_hp(reward["amount"])

        elif reward["type"] == "attack":
            player.attack += reward["amount"]

        elif reward["type"] == "defense":
            player.defense += reward["amount"]
        

        # Keep track of the selected reward
        self.loot = reward["name"]

        #keeps track of the selected reward
        self.loot = reward["name"]

    
    def access_chest(self, player, choice=None, game_log = None):
        with self.restrict:
            if self.opened:
                return f"{self.opened_by} already opened the chest"

            #the player now has to select a chest 
            if choice is None:
                self.show_rewards(player)
                return "Choose a reward (1 - 3)"

            if choice not in range(1, 4):
                return "Invalid choice! Choose a reward from (1 - 3)."
            
            final_reward = self.chest_loot[choice - 1]

            #adds the reward
            self.give_reward(player, final_reward)
            self.opened = True
            self.opened_by = player.name

            res = f"{player.name} claimed {final_reward['name']} from the chest!"
            
            if game_log is not None:
                game_log.add_event("chest", res)

            return res
    

    
    def to_dict(self):
        return {
            "chest_loot": self.chest_loot,
            "loot": self.loot,
            "buffs": self.buffs,
            "buff": self.buff,
            "opened": self.opened,
            "opened_by": self.opened_by
        }
    
    @classmethod
    def from_dict(cls, data):
        chest = cls()

        chest.chest_loot = data.get("chest_loot", chest.chest_loot)
        chest.loot = data.get("loot")
        chest.buffs = data.get("buffs", chest.buffs)
        chest.buff = data.get("buff")
        chest.opened = data["opened"]
        chest.opened_by = data["opened_by"]

        return chest