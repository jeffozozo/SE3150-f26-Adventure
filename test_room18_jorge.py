# Unit tests for Room 18 - The Forgotten Library
#
# Run with:  pytest -v test_room18_jorge.py
#
# Two pytest features are used here:
#   capsys      - captures what the room prints, so a test can check the text
#   monkeypatch - temporarily replaces input() with a "fake user" that
#                 types the answers we give it

from Room18_jorge import Room
from player import Player


def make_player():
    return Player("Tester", 100, "healthy", 0)


def fake_user(monkeypatch, typed_lines):
    # Every time the room calls input(), the next line in the list is "typed".
    def fake_input(prompt=""):
        return typed_lines.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)


# ---------------------------------------------------------------
# Example tests - one of each kind, to copy from
# ---------------------------------------------------------------

def test_room_starts_with_door_locked_and_key_hidden():
    # Plain asserts on the room's starting values.
    room = Room()
    assert room.room_num == 18
    assert room.exits == ["north", "down"]
    assert room.door.state == "locked"
    assert room.find_in_room("book") != None
    assert room.find_in_room("key") == None


def test_cannot_leave_while_door_is_locked(capsys):
    # capsys: check what the room printed.
    room = Room()
    assert room.move("north") == None
    assert "locked" in capsys.readouterr().out


def test_reading_book_reveals_key():
    # do_command: send a command the same way a player would type it.
    room = Room()
    player = make_player()

    room.do_command("read book", player)

    assert room.key_found == True
    assert room.find_in_room("key") != None


def test_using_key_unlocks_door_and_adds_score():
    # Several commands in a row to get to the end of the puzzle.
    room = Room()
    player = make_player()
    room.do_command("read book", player)
    room.do_command("take key", player)

    room.do_command("use key", player)

    assert room.door.state == "unlocked"
    assert player.score == 10


def test_quit_yes_returns_quit(monkeypatch):
    # monkeypatch: the fake user answers "y" when the room asks "Are you sure?"
    room = Room()
    fake_user(monkeypatch, ["y"])
    assert room.do_command("quit", make_player()) == "quit"


# ---------------------------------------------------------------
# TODO: Your tests go below. Ideas for what still needs testing:
#
# Moving
#   - After the door is unlocked, "go north" and "move down" return the direction
#   - Short directions work ("n" -> "north")
#   - A direction that isn't an exit (like "west") returns None
#
# Puzzle
#   - Reading the book twice only drops ONE key
#   - Using the key while it's still on the floor does NOT unlock the door
#   - Using the key twice only gives the +10 score once
#
# get / take / drop / inventory
#   - "take book" puts it in the inventory and removes it from the room
#   - "get" works the same as "take"
#   - You can't take the door
#   - "drop book" puts it back in the room
#   - "inventory" prints the items you're holding
#
# look / help / hint / stats
#   - "look" with nothing after it describes the room
#   - "look door" shows its description and that it's locked
#   - "help" lists the commands
#   - "hint" says something different before and after reading the book
#   - "stats" prints the player's health and score
#   - An unknown command (like "dance") returns None and mentions help
#
# quit / enter (use fake_user)
#   - Answering "n" to quit keeps the player in the room (returns None)
#   - enter() sets player.current_room to 18
#   - A full playthrough: fake_user types the whole solution and
#     enter() returns "north"
# ---------------------------------------------------------------
