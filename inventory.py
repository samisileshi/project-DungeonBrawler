# Written by Wilson Huang
from typing import Any
from json import load

from playerstats import Player

INVENTORY_CAPACITY : int = 5

def load_items (path : str) -> Any :
    with open(path) as f : # Open the JSON file, and converts the items into list of dictionaries
        return load(f)

def count_item (inventory : list[dict[str, Any]], name : str) -> int :
    if not inventory : # No items left to check
        return 0

    if inventory[0]["name"] == name : # If the very first item is the item we are looking for
        return 1 + count_item(inventory[1:], name) # Count 1 and then add the amount in the rest of the list

    return count_item(inventory[1:], name) #If the first item we checked isnt the one we are looking for, keep looking

def display_equipment_and_inventory (inventory : list[dict[str, Any]], equipment : dict[str, dict[str, Any]]) -> None :
    print("Equipped Gear")

    for slot, item in equipment.items() : # Goes through each equipment slot
        if item : # Checks if the item is there
            name : str = item["name"] # Get the item name
        else : # If the item is not there, return empty
            name : str = "Empty"

        print(slot + ": " + name)

    print("\nInventory (" + str(len(inventory)) + "/" + str(INVENTORY_CAPACITY) + ")", end = "", flush = True)

    if not inventory : # If it is not in the inventory, return empty
        print("\nEmpty", end = "", flush = True)
    else :
        for i in range(len(inventory)) :
            print("\n" + str(i + 1) + ".", inventory[i]["name"], "(" + inventory[i]["rarity"], inventory[i]["type"]
                + ")", end = "", flush = True)

def change_gear_stat (player : Player, slot : str, amount : int ) -> None :  # Equips armors/weapons
    if slot == "weapon" :
        player.attack += amount
    else :
        player.defense += amount

def equip_item (player : Player, item : dict[str, Any]) -> str : # Equips items
    slot : str = item["type"]  # Gets the type of item they want to equip
    old_item : dict[str, Any] = player.equipment[slot] # Replaces the currently equipped item with new item
    player.inventory.remove(item)  # Remove the item from the inventory since its on the player now 

    if old_item : # If there was an item equipped already 
        change_gear_stat(player, slot, -old_item["value"]) # Remove the old items stat values
        player.inventory.append(old_item) # Add the item to the inventory
    player.equip_item(slot, item)  # Add the new item into the slot
    change_gear_stat(player, slot, item["value"]) # Add the new stat values 

    return "Equipped " + item["name"] + "." # Return what was equipped

def unequip_item (player : Player, slot : str) -> str :
    item = player.equipment[slot] 

    if not item: 
        return "Nothing is equipped in the " + slot + " slot."

    if len(player.inventory) >= INVENTORY_CAPACITY : # Checks if the inventory can hold it
        return "Your inventory is full."

    change_gear_stat(player, slot, -item["value"]) # Remove the old items stat values
    player.inventory.append(item) # Add it to inventory
    player.equipment[slot] = None # Empty the slot

    return "Unequipped " + item["name"] + "."

def use_item (player : Player, item : dict[str, Any]) -> str :
    if item["type"] == "healing" :
        if player.hp is player.maxhp :
            return "Your HP is already full." # If the player HP is already full

        player.modify_hp(item["value"]) # If its not full heal the HP 
        message : str = "Used " + item["name"] + ". HP: " + str(player.hp) + "/" + str(player.maxhp)
    elif item["type"] == "buff" :
        player.attack += item["value"] # Increase the players attack 
        player.buffs.append(item["name"]) # Record the buff used
        message : str = "Used " + item["name"] + ". Attack is now " + str(player.attack)
    elif item["type"] == "consumable" : 
        player.revivals += item["value"] 
        message : str = "Used " + item["name"] + ". Revivals: " + str(player.revivals)
    else : 
        return "That item can't be used."

    player.inventory.remove(item)

    return message

def inventory_menu (player : Player) -> None :
    while True : 
        display_equipment_and_inventory(player.inventory, player.equipment)

        if not player.inventory and not any(player.equipment.values()) : # No items and no gear, nothing to do
            return

        print("\nEnter an item number to equip/use it, [1] to unequip gear, or [2] to go back.")
        choice : str = input("> ").strip().lower()

        match choice :
            case "1" :
                return
            case "2" :
                print("\n[1] Weapon")
                print("[2] Armor")
                slot_choice : str = input("> ").strip()

                if slot_choice == "1" :
                    print("\n" + unequip_item(player, "weapon") + "\n")
                elif slot_choice == "2" :
                    print("\n" + unequip_item(player, "armor") + "\n")
                else :
                    print("\nInvalid choice.\n")

                continue
            case _ :
                pass

        if not choice.isdigit() or int(choice) > len(player.inventory) :
            print("\nInvalid choice.\n")
            continue

        item : dict[str, Any] = player.inventory[int(choice) - 1]

        if item["type"] in ["weapon", "armor"] :
            print("\n" + equip_item(player, item) + "\n")
        else :
            print("\n" + use_item(player, item) + "\n")