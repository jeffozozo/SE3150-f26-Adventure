# Room 18 - The Forgotten Library
#
# Puzzle:
#   The iron door is locked, so the player can't leave yet.
#   A brass key is hidden inside a book on the shelf.
#   1. Read (or use) the book  -> the key falls out onto the floor
#   2. Take the key
#   3. Use the key             -> the door unlocks (+10 score)
#   4. Go through one of the exits
#
# NOTE: The room number and exits below are placeholders until the
# instructor assigns this room a spot in map.txt.

from object import Object


# ---------------------------------------------------------------
# Objects
# Every object has to inherit from Object and write its own use().
# They don't need their own __init__ because Object's __init__
# already stores name, description, can_be_gotten, state, visible.
# ---------------------------------------------------------------

class Book(Object):
    def use(self):
        print("You flip through the yellowed pages of the book.")
        print("Most of it is old dungeon legends, but the middle pages are hollowed out!")
        self.state = "read"


class Key(Object):
    def use(self):
        print("The brass key looks like it would fit a big, old lock.")


class Door(Object):
    def use(self):
        if self.state == "locked":
            print("You pull on the iron door. It won't budge.")
        else:
            print("The iron door swings open easily now.")


# Lets the player type a short letter instead of the whole direction.
SHORT_DIRECTIONS = {
    "n": "north",
    "s": "south",
    "e": "east",
    "w": "west",
    "u": "up",
    "d": "down",
}


class Room:

    def __init__(self):
        # TODO: change these to match this room's entry in map.txt
        self.room_num = 18
        self.exits = ["north", "down"]

        # True once the key has fallen out of the book.
        self.key_found = False

        # The objects are saved on self so the room's puzzle code can find them.
        # Order of values: name, description, can_be_gotten, state, visible
        self.book = Book("book", "A thick, dusty book titled 'Legends of the Deep'.", True, "unread", True)
        self.key = Key("key", "A small brass key with a skull carved into it.", True, None, True)
        self.door = Door("door", "A heavy iron door with a large keyhole.", False, "locked", True)

        # Objects lying in the room right now. The key is NOT here yet,
        # it gets added when the player reads the book.
        # (This list is made inside __init__ so every Room() gets its own list.)
        self.objects = [self.book, self.door]

    # -----------------------------------------------------------
    # Main loop - Adventure.py calls this when the player arrives.
    # -----------------------------------------------------------

    def enter(self, player):
        player.current_room = self.room_num
        self.describe_room()

        while True:
            command = input("> ")
            result = self.do_command(command, player)

            # do_command returns a direction or "quit" when the player
            # leaves. Otherwise it returns None and we keep looping.
            if result != None:
                return result

    def do_command(self, command, player):
        # The command is split into a verb and a target.
        # Example: "take key" -> verb = "take", target = "key"
        # Having this in its own function makes it easy to test,
        # because a test can call it without typing anything.
        parts = command.lower().strip().split(" ", 1)
        verb = parts[0]
        if len(parts) > 1:
            target = parts[1].strip()
        else:
            target = ""

        if verb in ["go", "move"]:
            return self.move(target)
        elif verb == "look":
            self.look(target, player)
        elif verb in ["get", "take"]:
            self.get(target, player)
        elif verb == "drop":
            self.drop(target, player)
        elif verb == "use":
            self.use(target, player)
        elif verb == "read":
            self.read(target, player)
        elif verb == "inventory":
            player.show_inventory()
        elif verb == "stats":
            player.print_stats()
        elif verb in ["help", "?"]:
            self.show_help()
        elif verb == "hint":
            self.show_hint()
        elif verb == "quit":
            return self.quit_game(player)
        else:
            print("You can't do that here. Type 'help' to see the commands.")

        return None

    # -----------------------------------------------------------
    # Required commands
    # -----------------------------------------------------------

    def describe_room(self):
        print("You are in a forgotten library. Tall wooden shelves full of rotting")
        print("books line the walls, and a single candle flickers on a reading desk.")
        print("A heavy iron door is set into the far wall. It is " + self.door.state + ".")
        print("Exits: " + ", ".join(self.exits))

        # Only list the things the player could pick up.
        for item in self.objects:
            if item.can_be_gotten:
                print("There is a " + item.name + " here.")

    def move(self, direction):
        if direction in SHORT_DIRECTIONS:
            direction = SHORT_DIRECTIONS[direction]

        if direction not in self.exits:
            print("You can't go that way.")
            return None

        if self.door.state == "locked":
            print("The iron door is locked. You can't leave yet.")
            return None

        print("You head " + direction + ".")
        return direction

    def look(self, target, player):
        if target == "":
            self.describe_room()
            return

        # Scenery: things you can look at but that aren't objects.
        if target in ["shelf", "shelves"]:
            print("Rows of rotting books. One thick book looks newer than the rest.")
            return

        item = self.find_item(target, player)
        if item == None:
            print("You don't see a " + target + " here.")
            return

        print(item.description)
        if item.state != None:
            print("The " + item.name + " is " + item.state + ".")

    def get(self, target, player):
        if player.has_item(target):
            print("You already have the " + target + ".")
            return

        item = self.find_in_room(target)
        if item == None:
            print("There is no " + target + " here.")
            return

        if not item.can_be_gotten:
            print("You can't pick up the " + item.name + ".")
            return

        self.objects.remove(item)
        player.inventory.append(item)
        print("You take the " + item.name + ".")

    def drop(self, target, player):
        item = player.get_item(target)
        if item == None:
            print("You don't have a " + target + ".")
            return

        player.inventory.remove(item)
        self.objects.append(item)
        print("You drop the " + item.name + ".")

    def show_help(self):
        print("Commands: go/move <direction>, look <thing>, get/take <thing>, drop <thing>,")
        print("          use <thing>, read <thing>, inventory, stats, hint, help, quit")
        print("Exits: " + ", ".join(self.exits))

    def show_hint(self):
        # The hint changes depending on how far the player has gotten.
        if not self.key_found:
            print("Hint: Books sometimes hide more than stories. Try reading one.")
        elif self.door.state == "locked":
            print("Hint: Pick up the key, then use it.")
        else:
            print("Hint: The door is open. Pick an exit and go!")

    def quit_game(self, player):
        answer = input("Are you sure? (y/n) ")
        if answer.lower().startswith("y"):
            player.print_stats()
            return "quit"
        return None

    # -----------------------------------------------------------
    # Puzzle commands
    # -----------------------------------------------------------

    def use(self, target, player):
        item = self.find_item(target, player)
        if item == None:
            print("You don't have a " + target + " to use.")
            return

        # Every object prints its own message...
        item.use()

        # ...and some of them also change the room.
        if item == self.book:
            self.reveal_key()
        elif item == self.key:
            self.unlock_door(player)

    def read(self, target, player):
        # "read book" does the same thing as "use book".
        if target == "book":
            self.use("book", player)
        else:
            print("There's nothing like that to read.")

    def reveal_key(self):
        if self.key_found:
            print("The hollow inside the book is empty now.")
            return

        self.key_found = True
        self.objects.append(self.key)
        print("A small brass key falls out of the book and lands on the floor!")

    def unlock_door(self, player):
        if not player.has_item("key"):
            print("You need to be holding the key to unlock the door.")
            return

        if self.door.state == "unlocked":
            print("The door is already unlocked.")
            return

        self.door.state = "unlocked"
        player.score = player.score + 10
        print("You turn the key in the lock. CLICK! The iron door is unlocked.")

    # -----------------------------------------------------------
    # Helpers for finding objects
    # -----------------------------------------------------------

    def find_in_room(self, name):
        for item in self.objects:
            if item.name.lower() == name.lower():
                return item
        return None

    def find_item(self, name, player):
        # Look in the player's inventory first, then in the room.
        item = player.get_item(name)
        if item == None:
            item = self.find_in_room(name)
        return item
