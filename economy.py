# Written by Wilson Huang
import argparse
from inventory import INVENTORY_CAPACITY, load_items, count_item
from playerstats import Player

RARITY_VALUE = {"Common" : 1, "Rare" : 2, "Epic" : 3 } # Assign rarity values

game_client = None 

def buy_item (player, item) :
    if player.coins < item["price"] : # Checks if the player is able to afford the item
        print("\nNot Enough Coins\n")

        return

    if len(player.inventory) >= INVENTORY_CAPACITY : # Checks if the player has enough inventory space
        print("\nYour inventory is full\n")

        return

    
    if game_client : 
        reply = game_client.request({"type" : "shop_buy", "player" : player.username, "item" : item["name"]})

        if reply is None :
            print("\nCould not reach the server. Nothing was bought.\n")
            return

        if not reply.get("ok") :
            print("\n" + reply.get("error", "Purchase failed.") + "\n")
            return

    
    player.coins -= item["price"] # Subtract the player coins from the item price
    player.inventory.append(item) # Add the item to the inventory
    owned = count_item(player.inventory, item["name"]) # Count the amount of copies the player has and store it
    print("\nPurchased", item["name"] + ". Coins Left:", player.coins, "You now own", owned, "of", item["name"] + "\n")

def value_per_coin(item): # Create a function to see the value of each you are spending
    return RARITY_VALUE.get(item["rarity"],1) / item["price"] # Rarity value / price

def suggest_purchase(player, items):
    sorted_items = sorted(items,key = value_per_coin, reverse = True) # Sort the items in terms of value per coin
    slots_left = INVENTORY_CAPACITY - len(player.inventory) # Variable to store remaining slots
    coins_left = player.coins # Variable to store remaining coins
    chosen = []

    for item in sorted_items: # Runs for each item in the shop
        if item["price"] <= coins_left and slots_left > 0: # If the player can afford the item and can use it
            chosen.append(item["name"]) # Append the item to a list
            coins_left -= item["price"] # Checks how many coins are left for the algorithm to use
            slots_left -= 1 # Checks how many slots are left for the algorithm
    return chosen

SELL_RATE = 0.5 

def sell_price (item) : # How many coins an item sells for
    return int(item["price"] * SELL_RATE)

def sell_item (player, item) :
    player.inventory.remove(item) # Remove the item from the inventory
    player.coins += sell_price(item) # Give the player the coins they sold for
    print("\nSold", item["name"], "for", sell_price(item), "coins. Coins Left:", player.coins, "\n")

def sell_menu (player) :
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
        text = input("> ").strip() 

        if text == "0" :
            return

        if text.isdigit() and 1 <= int(text) <= len(player.inventory) : 
            sell_item(player, player.inventory[int(text) - 1])
        else :
            print("\nInvalid Choice\n")

def shop_menu (player, items) :
    while True : # Keep running until the player chooses to exit the shop
        print("==== SHOP ====")
        print("\nCoins:", player.coins)
        print("--------------")

        for i in range(len(items)) : # Display every item in the shop
            print("[" + str(i + 1) + "]", items[i]["name"], "Rarity:", items[i]["rarity"], items[i]["type"], "\b, Price is:", items[i]["price"], "coins")
        print("[" + str(len(items) + 1) + "] Leave")
        print("[" + str(len(items) + 2) + "] Suggest best purchase")
        print("[" + str(len(items) + 3) + "] Sell an item")
        text = input("> ").strip() # Gather input

        if not text.isdigit() : # Error checking 
            print("\nInvalid Choice\n")
            continue
        choice = int(text)

        if choice == (len(items) + 1) :
            break

        if choice == (len(items) + 2) :
            suggestion = suggest_purchase(player,items)
            if suggestion :
                print("\nBest deals for your coins:", ", ".join(suggestion) + "\n")
            else :
                print("\nYou cannot afford anything right now.\n")
        elif choice == (len(items) + 3) :
            sell_menu(player)

        elif choice >= 1 and choice <= len(items):
            buy_item(player,items[int(choice) - 1])
        else :
            print("\nInvalid Choice\n")
