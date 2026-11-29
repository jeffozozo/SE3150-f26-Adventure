
from object import Object


class FragileHammer(Object):

    def __init__(self, name, description, can_be_gotten, state, visible):
        # Call the superclass constructor
        super().__init__(name, description, can_be_gotten, state, visible)

    def use(self):
        # The hammer breaks upon use.
        if self.state == "working":
            self.state = "broken"
            print("The hammer breaks upon use.\r\n")
        else:
            print("The hammer is broken and unusable.\r\n")


class Room:

    def __init__(self):
        self.room_num = 1

        self.description = (
            "Stone bricks line the walls and floors in varying states of decay. \r\n"
            "Along the walls are the remains of shelves and racks. \r\n"
            "Tables are strewn about the room, destroyed and rotten. \r\n"
            "There might be something useful in the mess. In the center lies a \r\n"
            "ladder going down into a hole with dilapidated railings, and next \r\n"
            "to it is one undestroyed table with a sturdy vase on top. \r\n"
            "Around it, in the center of the north and east walls, are holes \r\n"
            "carved out of the stone with tunnels running into the dark. \r\n"
            "Before each of the exits to this room are markings of some sort, \r\n"
            "each unique to the exit.\r\n"
        )

        self.exits = ["north", "east", "down"]
        self.objects = []

        # Track whether the vase has been broken
        self.vase_broken = False

        # Track whether the room has been searched
        self.searched = False

    def enter(self, player):
        # Describe entering from room 0
        if player.current_room == 0:
            print(
                "As you open your eyes and find yourself somewhere entirely \r\n"
                "new, a wave of nausea crashes into you momentarily as you \r\n"
                "look around. Shadows dance along the floor as torches \r\n"
                "flicker behind you.\r\n"
            )

        # Set the player's current room
        player.current_room = self.room_num

        # Describe the room depending on the lamp state
        self.describe_room(self.get_lamp_state(player))

        # Listen for player input
        while True:
            parts = input("> ").lower().split(maxsplit=1)

            if not parts:
                continue

            command = parts[0]
            target = parts[1].strip() if len(parts) > 1 else ""

            if command in ["move", "go"]:
                travel_direction = self.move(target)

                if travel_direction is not None:
                    return travel_direction

            elif command == "look":
                self.look(target, player, self.get_lamp_state(player))

            elif command == "search":
                self.search(player)

            elif command == "drop":
                self.drop(target, player)

            elif command == "use":
                self.use(target, player)

            elif command == "inventory":
                self.show_inventory(player)

            elif command == "stats":
                self.show_stats(player)

            elif command in ["help", "?"]:
                self.show_help()

            elif command == "hint":
                self.show_hint()

            elif command == "quit":
                if self.quit_game(player) == "quit":
                    return "quit"

            else:
                self.unknown_command()

    def describe_room(self, lamp_state):
        if lamp_state == "on":
            print(self.description)

            if self.objects:
                for obj in self.objects:
                    print(f"There is a {obj.name} here.\r\n")

        else:
            print(
                "Beyond the light of the torches behind you \r\n"
                "the room is bathed in darkness.\r\n"
            )

    def move(self, direction):
        direction = direction.lower()

        if direction in [
            "n", "north",
            "e", "east",
            "d", "down", "hole", "ladder"
        ]:

            print("You travel " + direction)

            if direction in ["n", "north"]:
                travel_direction = "north"

            elif direction in ["e", "east"]:
                travel_direction = "east"

            else:
                travel_direction = "down"

            return travel_direction

        else:
            print("You can't go that way.\r\n")
            return None

    def drop(self, item_name, player):
        item = self.get_item_from_inventory(item_name, player)

        if item is None:
            print(f"You don't have the {item_name}.\r\n")
            return

        # Remove the item from inventory and put it in the room
        player.inventory.remove(item)
        self.objects.append(item)

        print(f"You drop the {item.name}.\r\n")

    def use(self, item_name, player):
        item = self.get_item_from_inventory(item_name, player)

        if item is None:
            item = self.get_item_from_object_list(item_name)

        if item is None:
            print("You can't use that.\r\n")
            return

        # Handle the fragile hammer specifically
        if isinstance(item, FragileHammer):

            if self.vase_broken:
                print("The vase has already been broken.\r\n")
                return

            if item.state == "broken":
                print("The hammer is broken and unusable.\r\n")
                return

            print(
                "You smash open the vase with the hammer, and the dusty \r\n"
                "remains of something long lost to time scatter into the air. \r\n"
                "Although you do feel a little happier.\r\n"
            )

            self.vase_broken = True
            player.score += 1
            item.use()
            return

        # Other objects handle their own use behavior
        item.use()

    def look(self, target, player, lamp_state):
        if target == "":
            self.describe_room(lamp_state)
            return

        # Check which wall the player is looking at
        if target in ["n", "north"]:
            print(
                "Near the north exit are drawings made by someone before \r\n"
                "you, skulls in a pile with a pair of eyes staring at you \r\n"
                "sitting above them.\r\n"
            )
            return

        elif target in ["e", "east"]:
            print(
                "A dark pit is scrawled against the stone \r\n"
                "with a closed eye next to it.\r\n"
            )
            return

        elif target in ["d", "down", "hole", "ladder"]:
            print(
                "A door is drawn on the floor with chains and a lock on it.\r\n"
            )
            return

        # Check inventory and room objects
        item = self.get_item_from_inventory(target, player)

        if item is None:
            item = self.get_item_from_object_list(target)

        if item is None:
            print("There is nothing like " + target + " to look at.\r\n")
            return

        if target.lower().strip() == item.name.lower().strip():
            print(item.description)

            if item.state is not None:
                print(f"The {item.name} is {item.state}\r\n")

    def search(self, player):
        if not self.searched:
            print(
                "Among the crashed shelves you find an old, fragile hammer. \r\n"
                "Hammer added to inventory.\r\n"
            )

            fragile_hammer = FragileHammer(
                "Hammer\r\n",
                "A worn and fragile hammer, looks like it will only be \r\n"
                "useful once.\r\n",
                True,
                "working\r\n",
                True
            )

            player.inventory.append(fragile_hammer)
            self.searched = True

        else:
            print("The room has nothing of value left.\r\n")

    def show_inventory(self, player):
        player.show_inventory()

    def show_stats(self, player):
        player.print_stats()

    def quit_game(self, player):
        if input("Are you sure? (y/n) \r\n").lower().startswith("y"):
            player.print_stats()
            return "quit"

    def show_help(self):
        print(
            "Commands: go, move, look, search, drop, use, \r\n"
            "inventory, stats, help, hint, quit\r\n"
        )

    def show_hint(self):
        print(
            "There might be something useful in the vase \r\n"
            "if you can find something to break it.\r\n"
        )

    def unknown_command(self):
        print(
            "You can't do that here. Try something else or type \r\n"
            "'help' for options or 'hint' for a clue.\r\n"
        )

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

    def get_lamp_state(self, player):
        if player.has_item("lamp"):
            return player.get_item("lamp").state

        return "off"
