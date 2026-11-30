from object import Object
from player import Player
import sys  # For exiting the game
import itertools

class Hammer(Object):
    def __init__(self, name, description, can_be_gotten, state, visible):
        super().__init__(name, description, can_be_gotten, state, visible)

    def look(self):
        if self.state == "shaking":
            print(f"The Hammer is shaking as if it knows there is work to be done nearby.")
        else:
            print(f"The Hammer is still with the rune still glowing.")

    def use(self): 
        if self.state == "shaking":
            if Fish_Bowl.state == "intact" and Fish_Bowl.visible == True and Fish_Bowl.nearby == True:
                print(f"You swing the hammer and break the fish bowl.")
                Fish_Bowl.state == "broken"
            self.state = "still"  
        else:
            self.state = "still"
            print(f"Just as the intension of swinging the hammer pops into your mind it suddenly becomes impossible to swing.")
            ("Hammer", "A standard Blacksmith's hammer but it has a red glowing rune on its handle.", True, "still", True)

class Mirror(Object):
    def __init__(self, name, description, can_be_gotten, state, visible):
        super().__init__(name, description, can_be_gotten, state, visible)

    def look(self):
        if Room.current_room_version != "Real_Room":
            print(f"In the mirror you see the original room (Real_Room).")
        elif self.state == "facing west":
            print(f"In the mirror there is a reflection of you and the room you are in.")
        elif self.state == "facing south":
            print(f"In the mirror you see a shady cave like room (Cave_Room).")
        elif self.state == "facing east":
            print(f"In the mirror you see a room with a large aquarium and a wall sized window overlooking space (Space_Room).")
        elif self.state == "facing north":
            print(f"In the mirror you see a glowing room that looks like a Forge (Forge Room).")

    def use(self):
        if Room.current_room_version == "Real_Room": 
            if self.state == "facing west":
                print("You cannot enter the mirror.")
            elif self.state == "facing south":
                print(f"You walk through the mirror.")
                Room.current_room_version = "Cave_Room"
                if Rowboat.visible == True:
                    if Fish_Bowl.visible == True:
                        Room.objects = ["Mirror", "Fishing Rod", "Fish Bowl"]
                        Hammer.state = "shaking"
                    else:
                        Room.objects = ["Mirror", "Fishing Rod"]

            elif self.state == "facing east":
                print(f"You walk through the mirror.")
                Room.current_room_version = "Space_Room"
                if Fish_Bowl.state == "broken":
                    Room.objects = ["Mirror", "Small Boat", "Treasure Chest"]
                    Hammer.state = "shaking"
                else:
                    Room.objects = ["Mirror", "Small Boat"]

            elif self.state == "facing north":
                print(f"You walk through the mirror.")
                Room.current_room_version = "Forge_Room"
                if Hammer.visible == True:
                    Room.objects = ["Mirror", "Hammer"]
                else:
                    if T_Chest.state == "broken":
                        Room.objects = ["Mirror", "Vase"]
                        Hammer.state = "shaking"
                    else:
                        Room.objects = ["Mirror"]
        else:
            print(f"You walk back through the mirror.")
            Room.current_room_version = "Real_Room"
            Room.objects = ["Mirror", "Note"]
            Hammer.state = "still"
        ("Mirror", "An antique standing mirror on a rotating base.", False, self.state, True)

class Small_Boat(Object):
    def __init__(self, name, description, can_be_gotten, state, visible):
        super().__init__(name, description, can_be_gotten, state, visible)

    def look(self):
        if self.state == "used":
            print(f"The small decorational boat is floating in the small aquarium tank.")
        else:
            print(f"It's a small decorational boat that has not yet been placed inside the tank.")

    def use(self):
        if self.state == "unused":
            print(f"You place the small decorational boat in the small aquarium tank.")
            self.state = "used"
            Rowboat.visible = True
            Fishing_Rod.visible = True
        else:
            self.state = "used"
            print(f"The small decorational boat has already be placed.")
            ("Small Boat", "A small decorational boat.", False, "used", True)

class Rowboat(Object):
    def __init__(self, name, description, can_be_gotten, state, visible):
        super().__init__(name, description, can_be_gotten, state, visible)

    def look(self):
        if self.visible == True:
            print(f"It's an old Rowboat with a fishing rod inside.")
            
    ("Rowboat", "An old Rowboat.", False, "", False)

class Fishing_Rod(Object):
    def __init__(self, name, description, can_be_gotten, state, visible):
        super().__init__(name, description, can_be_gotten, state, visible)
        self.nearby = False

    def look(self):
        if self.visible == True:
            print(f"It's an old fishing rod.")

    def use(self):
        if self.visible == True and self.nearby == True:
            if self.state == "unused":
                print(f"You use the fishing rod. You caught a fish bowl!")
                self.state = "used"
                Fish_Bowl.visible = True  
            else:
                self.state = "used"
                print(f"you have already used the fishing rod.")
                ("Fishing Rod", "An old fishing rod.", False, "used", True)

class Fish_Bowl(Object):
    def __init__(self, name, description, can_be_gotten, state, visible):
        super().__init__(name, description, can_be_gotten, state, visible)
        self.nearby = False

    def look(self):
        if self.visible == True:
            if self.state == "broken":
                print(f"The fish bowl is just a pile of shattered glass now.")
            else:
                print(f"It's a small fish bowl, a bit dirty but still intact.")

    ("Fish Bowl", "A glass fish bowl.", False, "intact", False)


class Room:

    objects = []

    def __init__(self):
        self.room_num = 6
        self.room_descriptions = [
            #Real_Room
            "The room looks like it would be in a victorian era palace with a wall of windows at the back wall \n"
            "that shows only thick fog like of a foggy overcast day. The room contains a table in one corner with a note on it,\n"
            "an antique wooden standing mirror in the center of the room. on the west wall there is an exit door and\n"
            "outside through the windows you feel there is an exit down.",

            #Cave_Room
            "The room looks like a shady cave with a single ray of light beaming through a hole in the ceiling casting \n"
            "light on the underground lake on the other side if the cave. In the room there is the mirror you entered from\n"
            "and an old wooden dock that leads out to the lake.\n",

            #Cave_Room (with Rowboat)
            "The room looks like a shady cave with a single ray of light beaming through a hole in the ceiling casting \n"
            "light on the underground lake on the other side if the cave. In the room there is the mirror you entered from,\n"
            "an old wooden dock that leads out to the lake and at the end of the dock there is now a Rowboat.\n",

            #Space_Room 
            "The room looks like a futuristic indoor aquarium but by looking out the wall sized windows of the room it becomes\n"
            "apparent that the room is actually an indoor aquarium aboard a space station orbiting an distant alien planet.\n" 
            "In the room there is the mirror you entered from, a huge wall sized aquarium taking up a large section of the room with\n"
            "an old treasure chest inside and on the other side of the room there is a smaller aquarium tank with an open top and a table\n"
            "next to it, and on that table there is a small decorational boat.\n",

            #Space_Room (boat decoration used)
            "The room looks like a futuristic indoor aquarium but by looking out the wall sized windows of the room it becomes\n"
            "apparent that the room is actually an indoor aquarium aboard a space station orbiting an distant alien planet.\n" 
            "In the room there is the mirror you entered from, a huge wall sized aquarium taking up a large section of the room with\n"
            "an old treasure chest inside and on the other side of the room there is a smaller aquarium tank with an open top that now has a\n"
            "small decorative boat inside\n",

            #Space_Room (fish bowl broken)
            "The room looks like a futuristic indoor aquarium but by looking out the wall sized windows of the room it becomes\n"
            "apparent that the room is actually an indoor aquarium aboard a space station orbiting an distant alien planet.\n" 
            "In the room there is the mirror you entered from, a huge broken wall sized aquarium taking up a large section of the room with\n"
            "an old treasure chest inside. The glass wall of the tank has been shattered.\n",

            #Forge_Room
            "The room looks like an old forge with a large fireplace on one side of the room and an anvil nearby\n"
            "In the room there is the mirror you entered from, a large anvil near the fireplace with a hammer resting on it\n"
            "and on a low shelf in the other corner sits a sturdy wooden crate.\n",

            #Forge_Room (hammer taken)
            "The room looks like an old forge with a large fireplace on one side of the room and an anvil nearby\n"
            "In the room there is the mirror you entered from, a large anvil near the fireplace where the hammer was found\n"
            "and on a low shelf in the other corner sits a sturdy wooden crate.\n",

            #Forge_Room (crate broken)
            "The room looks like an old forge with a large fireplace on one side of the room and an anvil nearby\n"
            "In the room there is the mirror you entered from, a large anvil near the fireplace where the hammer was found\n"
            "and on a low shelf in the other corner sits the sturdy wooden crate now broken open revealing a glass vase inside.\n",

            #Forge_Room (crate and vase broken)
            "The room looks like an old forge with a large fireplace on one side of the room and an anvil nearby\n"
            "In the room there is the mirror you entered from, a large anvil near the fireplace where the hammer was found\n"
            "and on a low shelf in the other corner sits the broken wooden crate with the broken shards of the glass vase inside.\n"

        ]
                
        #this is how you declare your exits. It doesn't matter what room they attach to, I'll worry about that in the global level. 
        self.exits = ["west","down"]

        self.current_room_version = "Real_Room"
        self.puzzle_solved = False

        self.mirror_directions = ["facing west", "facing south", "facing east", "facing north"]
        self._state_cycle = itertools.cycle(self.mirror_directions)
        Mirror.state = next(self._state_cycle)


    # this gets called when the player enters the room.
    def enter(self, player):
        player.current_room = self.room_num

        #this gets called when

        # step 1 - Print the room description
        self.describe_room()

        # step 2 - make your own command loop - watch carefully about how to parse commands:
        while True:
            command = input("> ").lower().strip()
            parts = command.split(" ", 1)
            command_base = parts[0]

            if len(parts) > 1:
                other_part = parts[1]
            else:
                other_part = ""

            #Do the command - You should make helper functions for each of these in your room as well.
            if command_base in ["move", "go"]:
                next = self.move(other_part)
                if(next != None):
                    return next
            
            elif command_base == "use":
                self.use(other_part, player)

            elif command_base in ["rotate mirror", "rotate"]:
                self.rotate_mirror(other_part, player)

            elif command_base == "look":
                self.look(other_part, player)

            elif command_base in ["get", "take"]:
                self.get(other_part, player)

            elif command_base in ["drop", "put"]:
                self.drop(other_part, player)

            elif command_base == "inventory":
                self.show_inventory(player)

            elif command_base == "stats":
                self.show_stats(player)

            elif command_base == "quit":
                if(self.quit_game(player) == "quit"):
                    return "quit"

            elif command_base in ["help", "?"]:
                self.show_help()
            
            elif command_base == "hint":
                self.show_hint()
            else:
                self.unknown_command()

    # Helper functions
    def describe_room(self):
        if Room.current_room_version == "Real_Room":
            print(self.room_descriptions[0])

        elif Room.current_room_version == "Cave_Room":
            if Small_Boat.state == "used":
                print(self.room_descriptions[2])
            else:
                print(self.room_descriptions[1])

        elif Room.current_room_version == "Space_Room":
            if Small_Boat.state == "used":
                print(self.room_descriptions[4])
            else:
                print(self.room_descriptions[1])
        if self.objects:
            for obj in self.objects:
                print(f"There is a {obj.name} here.")

    def move(self, direction):
        if direction in ["west", "w"]:
            if Room.current_room_version == "Real_Room":
                if Room.puzzle_solved == True:
                    print("You head through the door to the west.")
                    return "west"
                else:
                    print("The door to the west is locked, you need to get it open.")
                    return None
            else:
                print("You can't go that way from here.")
                return None
            
        elif direction in ["down", "d"]:
            if Room.current_room_version == "Real_Room":
                if Room.puzzle_solved == True:
                    print("You head out the window and down.")
                    return "down"
                else:
                    print("The window that lets you go down is locked, you need to get it open.")
                    return None
            else:
                print("You can't go that way from here.")
                return None
        
        else:
            print("You can't go that way.")
            return None

    def look(self, target, player):
        if(target == None or target == "" ):
            self.describe_room()
            return
    
        # Check if the object is in the room object list or in the player's inventory and print its description and status.
        # the table could have been an object if we wanted it to be - then it would be like the lamp. In this case we chose
        # not to make the table an object and it was handled special case above. 
        # this code is pretty generic can could probably be used without much modification in your room.
        item = self.get_item_from_inventory(target,player)
        if item == None:
            item = self.get_item_from_object_list(target)
            if item == None:
                print("There is nothing like " + target + " to look at.")
                return
            
        if target == item.name.lower().strip():
            print(item.description) 
            if(item.state != None): 
                print(f"The {item.name} is {item.state}")                   
            return
            
            print("looking at", target, "reveals nothing.")
            return
    

    # you can use this as well. haha get it? use this...
    def use(self, item_name, player):
        item = self.get_item_from_inventory(item_name,player)
        if(item == None):
            item = self.get_item_from_object_list(item_name)
        
        #this room only allows you to use the objects in the list or inventory. That is not a global constraint however and you can add whatever use functions you like.
        if(item == None):
            print("you can't use that.")
            return
        
        item.use()

        # custom lamp handling for the room.
        if item.name.lower() == "lamp" :
            if item.state == "off":
                self.description = "The room is pitch dark.\n"
            else:
                self.description = "The room is square with a small table in the corner. There is a door to the east and narrow passage to the north."

    def rotate_mirror(self):
        Mirror.state = next(self._state_cycle)
        print(f"You rotate the mirror. It is now {self.state}.")
    
    def get(self, item_name, player):

        # Check if the player already has the item in their inventory
        if player.has_item(item_name):
            print(f"You already have the {item_name}.")
            return
        
        item = self.get_item_from_object_list(item_name)
        if(item == None):
            print(f"{item_name} is not here.")
            return
        
        if not item.can_be_gotten:
            print(f"The {item.name} cannot be taken.")
            return

        # Add the object to the player's inventory and remove it from the room
        player.inventory.append(item)
        self.objects.remove(item)
        print(f"You take the {item.name} and add it to your inventory.")
        return
    


    def drop(self, item_name, player):
        item = self.get_item_from_inventory(item_name,player)
        if(item == None):
            print(f"You don't have the {item_name}.")
            return
        
        # remove the item from the inventory and put it in the object list
        player.inventory.remove(item)
        self.objects.append(item)
        print(f"You drop the {item.name}.")
        return 

    def show_inventory(self, player):
        player.show_inventory()

    def show_stats(self, player):
        player.print_stats()

    def quit_game(self, player):
        if input("Are you sure? (y/n) ").lower().startswith('y'):
            player.print_stats()
            return "quit"

    def show_help(self):
        print("Available commands: move, go, look, rotate, get, take, drop, inventory, stats, quit, help")

    def show_hint(self):
        print("The table looks interesting.")

    def unknown_command(self):
        print("You can't do that here. Try something else or type 'help' for options or 'hint' for a clue.")

    def get_item_from_inventory(self, item_name, player):
        for item in player.inventory:
            if item.name.lower() == item_name.lower():  
                return item
        return None    
    
    def get_item_from_object_list(self, item_name):
        for item in self.objects:
            if item.name.lower() == item_name.lower():
                return item
        return None
    
