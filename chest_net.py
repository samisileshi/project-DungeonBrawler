# Written by Youssouf Tive Madi
#   handles shared chest claims through the server
from typing import Any
from threading import Lock

# stores which players have claimed each chest
chest_claims : dict[str, str] = {}

# prevents claiming the same chest at once
# FIXME: just use `with Lock()`, you don't need to call the lock in the with block
#   -Ibrahim
chest_lock : lock = Lock()

def handle_chest_choice (message : dict[str, Any]) -> dict[str, Any] :
    player_name : str = message.get("player")
    chest_name : str = message.get("chest")
    choice : int = message.get("choice")

    # checks that the request has the required info
    if not player_name or not chest_name :
        return {"ok"    : False,
                "error" : "Missing player or chest name."}

    if not 1 <= choice <= 3 :
        return {"ok"    : False,
                "error" : "Choose a reward from 1 to 3."}

    with chest_lock :
        # stop another player from claiming an opened chest
        if chest_name in chest_claims :
            return {"ok"    : False,
                    "error" : f"This chest was already claimed by {chest_claims[chest_name]}."}

        # records the successful claim
        chest_claims[chest_name] : str = player_name

    return {"ok"    : True,
            "reply" : f"{player_name} claimed reward {choice} from {chest_name}."}

HANDLERS : dict[str, function]= {"chest_choice" : handle_chest_choice}
