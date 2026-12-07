# FIXME: obsolete class
#   -Ibrahim
# Written by Youssouf Tive Madi
# This will be where the player class will be
from typing import Any

class Player :
   def __init__ (self : Player, name : str) -> None :

       self.name : str = name
       self.max_hp : int = 100
       self.hp : int = self.max_hp
       self.score : int = 0
       self.sigils : int = 0
       self.doors_completed : int = 0
       self.inventory : list[dict[str, Any]] = []
       self.stats : dict[str, int] = {"attack"  : 10,
                                      "defense" : 5}

   def add_score (self : Player, amount : int ) -> None :
       self.score += amount
       self.sigils = self.score // 200
 
   def add_item (self : Player, item : dict[str, Any]) -> None :
       self.inventory.append(item)

   # displays the player's info
   def display(self : Player) -> dict[str, Any] :
       return {"name"            : self.name,
               "max_hp"          : self.max_hp,
               "score"           : self.score,
               "sigils"          : self.sigils,
               "doors_completed" : self.doors_completed,
               "inventory"       : self.inventory}