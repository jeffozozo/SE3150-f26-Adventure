from object import Object


# Oil can item that the player can pick up and use
class OilCan(Object):
    def __init__(self):
        super().__init__(
            "oil can",
            "A dented oil can with a long spout.",
            True,
            "full",
            True,
        )

    def use(self):
        if self.state == "empty":
            print("The oil can is already empty.")
            return False
        self.state = "empty"
        self.description = "A dented oil can. It is empty."
        print("You pour oil from the can.")
        return True


# Pulley bolted to the wall to lower the ladder
class Pulley(Object):
    def __init__(self):
        super().__init__(
            "pulley",
            "A heavy iron pulley bolted to the wall. It is rusted shut.",
            False,
            "rusted",
            True,
        )

    def use(self):
        if self.state == "rusted":
            print("The pulley is too rusted to move.")
            return False
        if self.state == "lowered":
            print("The pulley is already lowered.")
            return False

        self.state = "lowered"
        print("The pulley turns and lowers the rope ladder!")
        return True
        

class Room:
    def __init__(self):
        self.room_num = 7
        self.exits = ["south", "west", "up"]
        self.ladder_lowered = False
        self.objects = [OilCan(), Pulley()]

    # Prints the room description and visible items
    def describe_room(self):
        print("\nYou are in a damp stone cistern.")
        print("There is a passage to the south and a doorway to the west.")
        if self.ladder_lowered:
            print("A rope ladder hangs down from the hatch above, letting you go up.")
        else:
            print("A rope ladder is stuck high up on a rusted pulley below an open hatch.")
        for obj in self.objects:
            if obj.visible:
                print("You see a " + obj.name + " here.")

    # Helper to find an object in the room
    def find_object(self, name):
        for obj in self.objects:
            if obj.name.lower() == name.lower():
                return obj
        return None

    # Processes a single user command
    def handle_command(self, cmd, player):
        cmd = cmd.strip().lower()
        parts = cmd.split(" ", 1)
        verb = parts[0]
        target = parts[1] if len(parts) > 1 else ""

        # Movement commands
        if verb == "go" or verb == "move":
            if target not in self.exits:
                print("You can't go that way.")
                return None
            if target == "up" and not self.ladder_lowered:
                print("The hatch is too high to reach without lowering the ladder.")
                return None
            return target

        # Look at room or specific item
        elif verb == "look":
            if target == "":
                self.describe_room()
            else:
                item = player.get_item(target) or self.find_object(target)
                if item:
                    item.print_description()
                else:
                    print("You don't see that here.")

        # Pick up an item
        elif verb == "get" or verb == "take":
            item = self.find_object(target)
            if item and item.can_be_gotten:
                self.objects.remove(item)
                player.inventory.append(item)
                print("You picked up the " + item.name + ".")
            elif item:
                print("You can't take the " + item.name + ".")
            else:
                print("That isn't here.")

        # Drop an item into the room
        elif verb == "drop":
            item = player.get_item(target)
            if item:
                player.inventory.remove(item)
                self.objects.append(item)
                print("You dropped the " + item.name + ".")
            else:
                print("You don't have that.")

        # Use items to solve the pulley puzzle
        elif verb == "use":
            if target == "oil can":
                oil_can = player.get_item("oil can") or self.find_object("oil can")
                pulley = self.find_object("pulley")
                if not oil_can:
                    print("You don't have an oil can.")
                elif pulley and pulley.state != "rusted":
                    print("The pulley is already oiled.")
                elif pulley and oil_can.use():
                    pulley.state = "oiled"
                    pulley.description = "A heavy iron pulley coated in fresh oil."
                    print("You oiled the rusted pulley.")
            elif target == "pulley":
                pulley = self.find_object("pulley")
                if pulley and pulley.use():
                    self.ladder_lowered = True
                    player.score += 10
            else:
                item = player.get_item(target) or self.find_object(target)
                if item:
                    item.use()
                else:
                    print("You can't use that here.")

        elif verb == "inventory":
            player.show_inventory()

        elif verb == "stats":
            player.print_stats()

        elif verb == "help" or verb == "?":
            print("Commands: go/move [dir], look [item], get/take [item], drop [item], use [item], inventory, stats, hint, help/?, quit")

        elif verb == "hint":
            if self.ladder_lowered:
                print("You can go south, west, or up.")
            else:
                print("Try using the oil can on the rusted pulley.")

        # Confirm before quitting
        elif verb == "quit":
            ans = input("Are you sure? (y/n) ").strip().lower()
            if ans == "y":
                player.print_stats()
                return "quit"

        else:
            print("I don't understand that command.")

        return None

    # Main loop for Room 7
    def enter(self, player):
        player.current_room = self.room_num
        self.describe_room()
        while True:
            cmd = input("\n> ")
            result = self.handle_command(cmd, player)
            if result is not None:
                return result