class Room:

    def __init__(self):
        self.dead = False
        self.room_num = 17
        self.objects = []
        self.description = (
'''
    In this room three rough hewn tunnels converge. A steep limestone wall rises toward daylight. A narrow fissure in the wall leads away
    to the west. A dusty, level passageway disappears in the gloom to the south. Tunnel you are now in slopes down
    and opens into a MASSIVE arching cave opening. The fresh air in your face reminds you that you are still alive!
    Thick jungle spills into the cave with no discernable track out. An impossibly large, green spider spins a web on the
    left side of the cave, into the trees. It makes an ominous clicking sound.

    You can hear trickling water but you can't see a stream, it must be just into the jungle a ways.
'''
        )
        self.exits = ["south", "west", "up"]

    def enter(self, player):
        player.current_room = self.room_num
        self.dead = False

        # step 1 - Print the room description
        self.describe_room()

        # step 2 - make your own command loop - watch carefully about how to parse commands:
        while True:
            command = input("> ").lower().strip()
            parts = command.split(" ", 1)
            command_base = parts[0]

            if len(parts) > 1:
                other_part = parts[1].strip()
            else:
                other_part = ""

            #Do the command - You should make helper functions for each of these in your room as well.
            if command_base in ["move", "go"]:
                destination = self.move(other_part)
                if destination is not None:
                    return destination

            elif command_base == "use":
                self.use(other_part,player)

            elif command_base in ["look","search"]:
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


            if self.dead:
                player.health = 0
                return "quit"

    # Helper functions
    def describe_room(self):
        print(self.description)
        if self.objects:
            for obj in self.objects:
                print(f"There is a {obj.name} here.")

    def move(self, direction):
        if direction == "jungle":
            print("you creep down the hill past the spider and the ground seems a little mushy...")
            if input("Keep going? (y/n) ").strip().lower() == "y":
                print("You forge ahead, and sink up to your neck in quicksand. Better luck next time!")
                self.dead = True
            else:
                print("You back away onto solid ground.")
            return None

        if direction in ["holes","climb","wall","right","up","stalactites","tufas"]:
            print("""Nice! The limestone is perfect for climbing! The holes are a little dusty, and the tufas a little mossy but
the climbing is wonderful! You drift out right around the corner of the cave, and you notice that the edge of the jungle
is very wet. Probably a lot of quicksand down there. A small stream trickles off into the thick jungle below. The climb continues
up and right and you find yourself at the top of a rocky cliff overlooking a beautiful valley, with the sun just going down in the
distance. You've made it out!""")
            return "quit"

        if direction in self.exits:
            return direction

        print("You can't go that way.")
        return None

    def look(self, target, player):
        if(target == None or target == "" ):
            self.describe_room()
            return

        if target == "spider":
            print("getting close enough to look at the spider seems like a bad idea.")
            return
        if target in ("wall", "holes", "stalactites", "tufas"):
            print("Holes in the limestone make good handholds. The route leads up toward daylight.")
            return

        item = self.get_item_from_inventory(target, player)
        if item is None:
            item = self.get_item_from_object_list(target)
        if item is None:
            print(f"There is nothing like {target} to look at.")
            return

        print(item.description)
        if item.state is not None:
            print(f"The {item.name} is {item.state}")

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


    # this code could also probably be used verbatim
    def get(self, item_name, player):

        if item_name == "spider":
            print("you try to get the spider. It totally leaps on you and eats your head.")
            self.dead = True
            return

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
        print("Available commands: move, go, look, search, get, take, drop, use, inventory, stats, hint, quit, help")
        print("Directions: " + ", ".join(self.exits))

    def show_hint(self):
        print("Look at the limestone wall opposite the spider. If you see a way to climb, try 'go up'.")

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
