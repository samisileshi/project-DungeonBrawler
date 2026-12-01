# Written by Wilson Huang

import queue
import threading

STOCK_PER_ITEM = 3  # How many copies of an item the game's shop will start with 

shop_stock = {}  # Stores the amount of stock
stock_lock = threading.Lock()  # Stops players from buying the same copy of an item 
purchase_log = queue.Queue() 


def log_writer():
    while True:
        line = purchase_log.get() 

        with open("shop_log.txt", "a") as file:
            print(line, file=file)

threading.Thread(target=log_writer, daemon=True).start()

def handle_shop_buy(message):
    player_name = message.get("player")
    item_name = message.get("item")


    if not player_name or not item_name: # Does not allow if the player/item is not real
        return {"ok": False, "error": "Missing player or item name."}

    with stock_lock:  # Only one person at a time
        left = shop_stock.setdefault(item_name, STOCK_PER_ITEM)

        if left <= 0: # There is no stock left
            return {"ok": False, "error": item_name + " is sold out."}

        shop_stock[item_name] = left - 1
        purchase_log.put(player_name + " bought " + item_name + " (" + str(left - 1) + " left)")

    return {"ok": True, "left": left - 1} # Only take when the actions go through

HANDLERS = {
    "shop_buy": handle_shop_buy
}