# Written by Youssouf Tive Madi

# F5: Door completion and failure

from typing import Any

from playerstats import Player

# This is my door class
class Door :
    # This Door constructor replaces the new_door method
    def __init__ (self : Door, name : str, door_type : str, score_reward : int = 200) -> None :
        self.name : str = name
        self.door_type : str = door_type
        self.score_reward : int = score_reward

        # FIXME: self.completed_by can act like a boolean when it's None, so it can replace self.completed
        #   -Ibrahim
        self.completed : bool = False
        self.completed_by : Player = None
        self.failed_by : list[Player] = []

        # So rewards arent given more then once
        self.reward_given : bool = False

    # This method is the old resolve_door method but changed to fit the door class
    def resolve (self : Door, player : Player, success : bool) -> str :
        # checks if another player already completed this door.
        if self.completed :
            return "Door already completed."

        # checks if the current player successfully completed the door.
        if success :
            self.completed = True 
            self.completed_by = player.name 

            # checks that the reward has not already been given.
            if not self.reward_given :
                player.score += self.score_reward  
                self.reward_given = True  

            # count as completed door.
            player.doors_completed += 1 

            return "Door completed"

        # record the player's failed attempt.
        if player.name not in self.failed_by :
            self.failed_by.append(player.name)  

        # the door stays available after failure.
        return "Door failed"

    def can_attempt_door(self : Door) -> bool :
        # checks if the door was already completed.
        # FIXME: you can just return "not self.completed" instead of having an if statement and two returns
        #   -Ibrahim
        if self.completed :
            return False 
        
        return True 

    @staticmethod
    def count_comp_doors (doors : list[Door]) -> int :
        # base case is when the list is empty
        if not doors :
            return 0

        if doors[0].completed :
            current : int = 1
        else :
            current : int = 0

        # recursive case
        return current + Door.count_comp_doors(doors[1:])

    @staticmethod
    def door_menu (player, doors : list[Door]) -> None :
        #shows the menu until the player exits.
        while True :
            print("\nDoor Menu----")
            #displays all doors.
            for i, door in enumerate(doors):
                if door.completed:
                    status : str = "Completed"
                else:
                    status : str = "Available"

                print(i + 1, ":", door.name, "-", status)
                
            print("Press 0 to exit.")

            # asks the player to select door.
            print("\nChoose a door:")
            choice : str = input("> ")

            # exits
            if choice == "0" :
                break

            # checks its a number
            if choice.isdigit() :
                door_index : int = int(choice) - 1

                # FIXME: door_index should be less than len(doors), not less than or equal to
                #   -Ibrahim
                if 0 <= door_index < len(doors) :
                    selected_door : Door = doors[door_index]

                    # Check whether the door can be attempted.
                    # FIXME: can_attempt_door only takes the self parameter, this causes an error
                    #   -Ibrahim
                    if selected_door.can_attempt_door() :
                        print("\nSelected:", selected_door.name + "\n")
                    else :
                        print("\nDoor is already completed.\n")
                else :
                    print("\nInvalid door number.\n")
            else :
                print("\nNot a number.\n")

    def to_dict(self : Door) -> dict[str, Any] :
        # converts the door into a dictionary for JSON
        return {"name"         : self.name,
                "type"         : self.door_type,
                "score_reward" : self.score_reward,
                "completed"    : self.completed,
                "completed_by" : self.completed_by,
                "failed_by"    : self.failed_by,
                "reward_given" : self.reward_given}

    @classmethod
    def from_dict (cls : type[Door], data : dict[str, Any]) -> Door:
        # recreates a door from saved dictionary data.
        door : Door = cls(data["name"], data["type"], data["score_reward"])
        
        # restores its previous state.
        door.completed = data["completed"]
        door.completed_by = data["completed_by"]
        door.failed_by = data["failed_by"]
        door.reward_given = data["reward_given"]

        return door