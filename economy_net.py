# Written by Wilson Huang

from typing import Any
from queue import Queue
from threading import Thread, Lock

STOCK_PER_ITEM : int = 3  # How many copies of an item the game's shop will start with

shop_stock : dict[str, int] = {}  # Stores the amount of stock
stock_lock : lock = Lock()  # Stops players from buying the same copy of an item
purchase_log : Queue[str] = Queue()


def log_writer() -> None :
    while True :
        line : str = purchase_log.get()

        with open("shop_log.txt", "a") as file :
            print(line, file = file)

Thread(target = log_writer, daemon = True).start()

def handle_shop_buy (message : dict[str, Any]) -> dict[str, Any] :
    player_name : str = message.get("player")
    item_name : str = message.get("item")


    if not player_name or not item_name : # Does not allow if the player/item is not real
        return {"ok"    : False,
                "error" : "Missing player or item name."}

    with stock_lock :  # Only one person at a time
        left : int = shop_stock.setdefault(item_name, STOCK_PER_ITEM)

        if left <= 0 : # There is no stock left
            return {"ok"    : False,
                    "error" : item_name + " is sold out."}

        shop_stock[item_name] = left - 1
        purchase_log.put(player_name + " bought " + item_name + " (" + str(left - 1) + " left)")

    return {"ok"   : True,
            "left" : left - 1} # Only take when the actions go through

HANDLERS : dict[str, function] = {"shop_buy" : handle_shop_buy}