# Written by Youssouf Tive Madi
from playerstats import Player

# Make the game_state class

class GameState :
    def __init__ (self : GameState, player_one : Player, player_two : Player) -> None :
        # The list of players
        self.players : list[Player] = [player_one, player_two]
        # Starts at round 1
        self.round : int = 1
        self.is_game_over : bool = False

    # This method goes to the next round
    def next_round(self : GameState) -> None :
        self.round += 1

    def end_game(self : GameState) -> None :
        self.is_game_over = True