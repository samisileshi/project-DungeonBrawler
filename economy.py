# Written by Wilson Huang
from typing import Any

from playerstats import Player
from inventory import INVENTORY_CAPACITY, count_item
from client import GameClient

RARITY_VALUE : dict[str, int] = {"Common" : 1,
                                 "Rare"   : 2,
                                 "Epic"   : 3 } # Assign rarity values

def buy_item (player : Player, item : dict[str, Any], game_client : GameClient = None) -> None :
    if player.coins < item["price"] : # Checks if the player is able to afford the item
        print("\nNot Enough Coins\n")
        return

    if len(player.inventory) >= INVENTORY_CAPACITY : # Checks if the player has enough inventory space
        print("\nYour inventory is full\n")
        return
    
    if game_client : 
        reply : Any = game_client.request({"type"   : "shop_buy",
                                           "player" : player.username,
                                           "item"   : item["name"]})

        if not reply :
            print("\nCould not reach the server. Nothing was bought.\n")
            return

        if not reply.get("ok") :
            print("\n" + reply.get("error", "Purchase failed.") + "\n")
            return

    player.coins -= item["price"] # Subtract the player coins from the item price
    player.inventory.append(item) # Add the item to the inventory
    owned : int = count_item(player.inventory, item["name"]) # Count the amount of copies the player has and store it
    print("\nPurchased", item["name"] + ". Coins Left:", player.coins, "You now own", owned, "of", item["name"] + "\n")

def value_per_coin (item : dict[str, Any]) -> int : # Create a function to see the value of each you are spending
    return RARITY_VALUE.get(item["rarity"], 1) / item["price"] # Rarity value / price

def suggest_purchase (player : Player, items : dict[str, Any]) -> list[str] :
    sorted_items : dict[str, Any] = sorted(items, key = value_per_coin, reverse = True) # Sort the items in terms of value per coin
    slots_left : int = INVENTORY_CAPACITY - len(player.inventory) # Variable to store remaining slots
    coins_left : int = player.coins # Variable to store remaining coins
    chosen : list[str] = []

    for item in sorted_items: # Runs for each item in the shop
        if item["price"] <= coins_left and slots_left > 0: # If the player can afford the item and can use it
            chosen.append(item["name"]) # Append the item to a list
            coins_left -= item["price"] # Checks how many coins are left for the algorithm to use
            slots_left -= 1 # Checks how many slots are left for the algorithm
    return chosen

SELL_RATE : float = 0.5

def sell_price (item : dict[str, Any]) -> int : # How many coins an item sells for
    return int(item["price"] * SELL_RATE)

def sell_item (player : Player, item : dict[str, Any]) -> None :
    player.inventory.remove(item) # Remove the item from the inventory
    player.coins += sell_price(item) # Give the player the coins they sold for
    print("\nSold", item["name"], "for", sell_price(item), "coins. Coins Left:", player.coins, "\n")

def sell_menu (player : Player) -> None :
    while True : 
        print("==== SELL ====")
        print("\nCoins:", player.coins)
        print("--------------")

        if not player.inventory :
            print("You have nothing to sell.\n")
            return

        for i in range(len(player.inventory)) : # Display each item
            print("[" + str(i + 1) + "]", player.inventory[i]["name"], "Sells for:", sell_price(player.inventory[i]), "coins")
        print("[0] Back")
        text : str = input("> ").strip()

        if text == "0" :
            return

        if text.isdigit() and 1 <= int(text) <= len(player.inventory) : 
            sell_item(player, player.inventory[int(text) - 1])
        else :
            print("\nInvalid Choice\n")

def shop_menu (player : Player, items : dict[str, Any], game_client : GameClient = None) -> None :
    while True : # Keep running until the player chooses to exit the shop
        print("==== SHOP ====")
        print("\nCoins:", player.coins)
        print("--------------")

        for i in range(len(items)) : # Display every item in the shop
            print("[" + str(i + 1) + "]", items[i]["name"], "Rarity:", items[i]["rarity"], items[i]["type"], "\b, Price is:", items[i]["price"], "coins")
        print("[" + str(len(items) + 1) + "] Leave")
        print("[" + str(len(items) + 2) + "] Suggest best purchase")
        print("[" + str(len(items) + 3) + "] Sell an item")
        text : str  = input("> ").strip() # Gather input

        if not text.isdigit() : # Error checking 
            print("\nInvalid Choice\n")
            continue

        choice : int = int(text)

        if choice == len(items) + 1 :
            break

        if choice == len(items) + 2 :
            suggestion : list[str] = suggest_purchase(player, items)

            if suggestion :
                print("\nBest deals for your coins:", ", ".join(suggestion) + "\n")
            else :
                print("\nYou cannot afford anything right now.\n")
        elif choice == len(items) + 3 :
            sell_menu(player)
        elif 1 <= choice <= len(items):
            buy_item(player, items[int(choice) - 1], game_client)
        else :
            print("\nInvalid Choice\n")