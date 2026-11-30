from object import Object


class LuckyCoin(Object):
    def __init__(self):
        super().__init__(
            name="lucky coin",
            description="A worn brass coin stamped with a grinning skull and the number 7.",
            can_be_gotten=True,
            state="tarnished",
            visible=True,
        )
        self.aliases = ("coin",)

    def use(self):
        print("You flip the lucky coin. The skull lands face up. The dealer grins.")


class Room:
    def __init__(self):
        self.room_num = 3
        self.description = (
            "Welcome to The Last Hand, an abandoned underground casino.\n"
            "Flickering lights illuminate dusty gaming tables. A skeleton dealer\n"
            "waits for someone to play one final game. Try 'look dealer'.\n"
            "Open passages lead north, east, and west. Playing is optional."
        )
        # Destinations are defined in map_class.txt: north to 7, east to 13, west to 8.
        self.exits = ['north', 'east', 'west']
        self.objects = [LuckyCoin()]
        self.secret_number = 7
        # Adventure.py keeps this Room instance when the player leaves and returns.
        self.game_won = False

    def enter(self, player):
        player.current_room = self.room_num
        self.describe_room()
        while True:
            parts = input("> ").lower().split()
            if not parts:
                continue
            command = parts[0]
            target = " ".join(parts[1:])

            if command in ["go", "move"]:
                direction = self.move(target)
                if direction is not None:
                    return direction
            elif command == "look":
                self.look(target, player)
            elif command in ["get", "take"]:
                self.get(target, player)
            elif command == "drop":
                self.drop(target, player)
            elif command == "use":
                self.use(target, player)
            elif command == "play":
                self.play(target, player)
            elif command == "inventory":
                player.show_inventory()
            elif command == "stats":
                player.print_stats()
            elif command in ["help", "?"]:
                self.show_help()
            elif command == "hint":
                print(
                    "Try 'play [number]' with a number from 1 through 10. The dealer's\n"
                    "higher/lower clues narrow down the answer. The lucky coin may\n"
                    "offer a clue if you look at it. Playing is optional; all exits\n"
                    "are open. You can take the lucky coin from the floor."
                )
            elif command == "quit":
                if input("Are you sure? (y/n) ").strip().lower().startswith("y"):
                    player.print_stats()
                    return "quit"
                print("You stay in The Last Hand.")
            else:
                print("Command unavailable. Type 'help' for commands.")

    def describe_room(self):
        print(self.description)
        print("Exits: " + ", ".join(self.exits))
        for item in self.objects:
            if item.visible:
                print(f"There is a {item.name} on the floor.")

    def move(self, direction):
        direction = {"n": "north", "e": "east", "w": "west"}.get(direction, direction)
        if direction in self.exits:
            return direction
        print("You can't go that way.")
        return None

    @staticmethod
    def find_item(name, items):
        for item in items:
            if item.name.lower() == name.lower():
                return item
        for item in items:
            if name.lower() in getattr(item, "aliases", ()):
                return item
        return None

    def look(self, target, player):
        for prefix in ("at ", "the "):
            if target.startswith(prefix):
                target = target[len(prefix):]
        if not target:
            self.describe_room()
            return
        if target == "dealer":
            print(
                "The skeleton dealer taps a dusty table. 'Guess my number from 1\n"
                "through 10. Use play [number]. I'll tell you higher or lower.\n"
                "Win 10 score points once, with no cost to play.'"
            )
            return
        item = self.find_item(target, player.inventory)
        if item is None:
            item = self.find_item(target, [obj for obj in self.objects if obj.visible])
        if item is None:
            print(f"There is no {target} here to examine.")
            return
        item.print_description()

    def get(self, target, player):
        if not target:
            print("Take what? Use get/take [item].")
            return
        if self.find_item(target, player.inventory) is not None:
            print(f"You already have the {target}.")
            return
        item = self.find_item(target, self.objects)
        if item is None or not item.visible:
            print(f"There is no {target} here to take.")
            return
        if not item.can_be_gotten:
            print(f"The {item.name} cannot be taken.")
            return
        self.objects.remove(item)
        player.inventory.append(item)
        print(f"You take the {item.name}.")

    def drop(self, target, player):
        if not target:
            print("Drop what? Use drop [item].")
            return
        item = self.find_item(target, player.inventory)
        if item is None:
            print(f"You don't have the {target}.")
            return
        player.inventory.remove(item)
        # An item dropped by the player should be visible and available to recover.
        item.visible = True
        self.objects.append(item)
        print(f"You drop the {item.name}.")

    def use(self, target, player):
        if not target:
            print("Use what? Use use [item].")
            return
        item = self.find_item(target, player.inventory)
        if item is None:
            print(f"You must be carrying the {target} to use it.")
            return
        item.use()

    def play(self, target, player):
        try:
            guess = int(target)
        except ValueError:
            print("Use play [number], with a whole number from 1 through 10.")
            return
        if not 1 <= guess <= 10:
            print("Choose a whole number from 1 through 10.")
            return
        if self.game_won:
            print("The dealer bows. 'You already won my game. No more rewards.'")
        elif guess < self.secret_number:
            print("The dealer whispers, 'Higher.'")
        elif guess > self.secret_number:
            print("The dealer whispers, 'Lower.'")
        else:
            self.game_won = True
            player.score += 10
            print("The dealer applauds. 'Correct!' You earn 10 score points.")

    def show_help(self):
        print(
            "Commands:\n"
            "  go/move [direction] - leave north, east, or west (also n, e, w)\n"
            "  look [item/dealer] - examine something; look alone describes the room\n"
            "  'coin' is a shortcut for 'lucky coin' in item commands\n"
            "  get/take [item] - collect an item\n"
            "  drop [item] - leave an inventory item on the floor\n"
            "  use [item] - use an item you carry\n"
            "  play [number] - guess a number from 1 through 10\n"
            "  inventory, stats, help/?, hint, quit"
        )


if __name__ == "__main__":
    from player import Player

    Room().enter(Player("Casino visitor", 100, "healthy", 3))
