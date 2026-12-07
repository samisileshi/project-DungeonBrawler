# Written by Youssouf Tive Madi
#handles shared chest claims through the server
import threading

#stores which players have claimed each chest
chest_claims = {}

#prevents claiming the same chest at once a
chest_lock = threading.Lock()

def handle_chest_choice(message):
    player_name = message.get("player")
    chest_name = message.get("chest")
    choice = message.get("choice")

    #checks that the request has the required info
    if not player_name or not chest_name:
        return {"ok": False, "error": "Missing player or chest name."}

    if choice not in [1, 2, 3]:
        return {"ok": False, "error": "Choose a reward from 1 to 3."}

    with chest_lock:
        #stop another player from claiming an opened chest
        if chest_name in chest_claims:
            return {"ok": False, "error": f"This chest was already claimed by {chest_claims[chest_name]}."}

        #records the successful claim
        chest_claims[chest_name] = player_name

    return {"ok": True, "reply": f"{player_name} claimed reward {choice} from {chest_name}."}


HANDLERS = {
    "chest_choice": handle_chest_choice
}
