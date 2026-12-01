#Written by Youssouf Tive Madi
#This will be where the player class will be 
class Player:
   def __init__(self, name):

       self.name = name
       self.max_hp = 100
       self.hp = self.max_hp
       self.score = 0
       self.sigils = 0
       self.doors_completed = 0
       self.inventory = []
       self.stats = {
         "attack": 10,
         "defense": 5
       }

   def add_score(self, amount):
       self.score += amount
       self.sigils = self.score // 200
 
   def add_item(self, item):
       self.inventory.append(item)


   #displays the player's info
   def display(self):
       return {
           "name": self.name,
           "max_hp": self.max_hp,
           "score": self.score,
           "sigils": self.sigils,
           "doors_completed": self.doors_completed,
           "inventory": self.inventory
       }
