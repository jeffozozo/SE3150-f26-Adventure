
"""
Testing for Room 1.

AI Assistance Disclosure:
ChatGPT (OpenAI) was used to assist with reviewing,
debugging, and improving the pytest test cases.
All code was reviewed and tested by the author.
"""

from Room1_Kenneth import Room, FragileHammer
from player import Player

from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO


def run_room_commands(room, player, commands):
    output = StringIO()

    with patch("builtins.input", side_effect=commands):
        with redirect_stdout(output):
            result = room.enter(player)

    return result, output.getvalue()


def test_room_number():
    room = Room()
    assert room.room_num == 1


def test_room_exits():
    room = Room()
    assert room.exits == ["north", "east", "down"]


def test_search_adds_hammer_to_inventory():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.search(player)

    assert len(player.inventory) == 1
    assert player.inventory[0].name == "Hammer"
    assert player.inventory[0].state == "working"
    assert room.searched is True


def test_search_does_not_add_second_hammer():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.search(player)
    room.search(player)

    assert len(player.inventory) == 1
    assert room.searched is True


def test_look_north_only_describes_north_exit(capsys):
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.look("north", player, "on")

    output = capsys.readouterr().out.lower()

    assert "skulls" in output
    assert "dark pit" not in output
    assert "chains" not in output


def test_look_east_only_describes_east_exit(capsys):
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.look("east", player, "on")

    output = capsys.readouterr().out.lower()

    assert "dark pit" in output
    assert "skulls" not in output
    assert "chains" not in output


def test_look_down_only_describes_down_exit(capsys):
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.look("down", player, "on")

    output = capsys.readouterr().out.lower()

    assert "chains" in output
    assert "skulls" not in output
    assert "dark pit" not in output


def test_look_at_hammer_shows_description(capsys):
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.search(player)
    room.look("hammer", player, "on")

    output = capsys.readouterr().out.lower()

    assert "worn and fragile hammer" in output
    assert "working" in output


def test_look_at_invalid_object(capsys):
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.look("sword", player, "on")

    output = capsys.readouterr().out.lower()

    assert "nothing like sword" in output


def test_look_with_empty_target(capsys):
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.look("", player, "on")

    output = capsys.readouterr().out

    assert room.description in output


def test_describe_room_with_lamp_on(capsys):
    room = Room()

    room.describe_room("on")

    output = capsys.readouterr().out

    assert room.description in output
    assert "darkness" not in output


def test_describe_room_with_lamp_off(capsys):
    room = Room()

    room.describe_room("off")

    output = capsys.readouterr().out

    assert "darkness" in output
    assert room.description not in output


def test_describe_room_mentions_objects(capsys):
    room = Room()

    hammer = FragileHammer(
        "Hammer",
        "A fragile hammer.",
        True,
        "working",
        True
    )

    room.objects.append(hammer)
    room.describe_room("on")

    output = capsys.readouterr().out

    assert "There is a Hammer here." in output


def test_move_returns_correct_direction():
    room = Room()

    assert room.move("n") == "north"
    assert room.move("N") == "north"
    assert room.move("North") == "north"
    assert room.move("north") == "north"

    assert room.move("e") == "east"
    assert room.move("E") == "east"
    assert room.move("East") == "east"
    assert room.move("east") == "east"

    assert room.move("d") == "down"
    assert room.move("D") == "down"
    assert room.move("Down") == "down"
    assert room.move("down") == "down"
    assert room.move("hole") == "down"
    assert room.move("Hole") == "down"
    assert room.move("ladder") == "down"
    assert room.move("Ladder") == "down"


def test_move_returns_none_for_invalid_direction():
    room = Room()

    assert room.move("west") is None
    assert room.move("south") is None
    assert room.move("up") is None
    assert room.move("invalid") is None


def test_using_hammer_breaks_vase_and_hammer():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.search(player)
    room.use("hammer", player)

    hammer = player.inventory[0]

    assert room.vase_broken is True
    assert hammer.state == "broken"
    assert player.score == 1


def test_using_broken_hammer_does_not_break_vase():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    hammer = FragileHammer(
        "Hammer",
        "A fragile hammer.",
        True,
        "broken",
        True
    )

    player.inventory.append(hammer)
    room.use("hammer", player)

    assert room.vase_broken is False
    assert hammer.state == "broken"
    assert player.score == 0


def test_using_hammer_on_broken_vase_does_not_add_score():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.search(player)
    room.use("hammer", player)

    original_score = player.score

    room.use("hammer", player)

    assert player.score == original_score
    assert room.vase_broken is True
    assert player.inventory[0].state == "broken"


def test_use_invalid_item(capsys):
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.use("sword", player)

    output = capsys.readouterr().out.lower()

    assert "can't use that" in output


def test_drop_moves_item_from_inventory_to_room():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    hammer = FragileHammer(
        "Hammer",
        "A fragile hammer.",
        True,
        "working",
        True
    )

    player.inventory.append(hammer)
    room.drop("hammer", player)

    assert hammer not in player.inventory
    assert hammer in room.objects


def test_drop_fails_when_player_does_not_have_item(capsys):
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    room.drop("hammer", player)

    output = capsys.readouterr().out

    assert "don't have the hammer" in output.lower()
    assert len(room.objects) == 0
    assert len(player.inventory) == 0


def test_drop_then_look_at_item(capsys):
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    hammer = FragileHammer(
        "Hammer",
        "A fragile hammer.",
        True,
        "working",
        True
    )

    player.inventory.append(hammer)
    room.drop("hammer", player)
    room.look("hammer", player, "on")

    output = capsys.readouterr().out.lower()

    assert "fragile hammer" in output
    assert "working" in output
    assert hammer in room.objects


def test_get_item_from_inventory_returns_item():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    hammer = FragileHammer(
        "Hammer",
        "A fragile hammer.",
        True,
        "working",
        True
    )

    player.inventory.append(hammer)

    assert room.get_item_from_inventory("hammer", player) == hammer


def test_get_item_from_inventory_returns_none_when_missing():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    assert room.get_item_from_inventory("hammer", player) is None


def test_get_item_from_object_list_returns_item():
    room = Room()

    hammer = FragileHammer(
        "Hammer",
        "A fragile hammer.",
        True,
        "working",
        True
    )

    room.objects.append(hammer)

    assert room.get_item_from_object_list("hammer") == hammer


def test_get_item_from_object_list_returns_none_when_missing():
    room = Room()

    assert room.get_item_from_object_list("hammer") is None


def test_entering_room_updates_player_location():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    result, output = run_room_commands(
        room,
        player,
        ["go north"]
    )

    assert player.current_room == 1
    assert result == "north"


def test_room_processes_search_command():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    result, output = run_room_commands(
        room,
        player,
        ["search", "go north"]
    )

    assert len(player.inventory) == 1
    assert player.inventory[0].name == "Hammer"
    assert room.searched is True


def test_room_processes_use_command():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    result, output = run_room_commands(
        room,
        player,
        ["search", "use hammer", "go north"]
    )

    assert room.vase_broken is True
    assert player.inventory[0].state == "broken"
    assert player.score == 1


def test_room_processes_drop_command():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    result, output = run_room_commands(
        room,
        player,
        ["search", "drop hammer", "go north"]
    )

    assert len(player.inventory) == 0
    assert len(room.objects) == 1
    assert room.objects[0].name == "Hammer"
    assert result == "north"


def test_room_processes_look_command():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    result, output = run_room_commands(
        room,
        player,
        ["look north", "go east"]
    )

    assert "skulls" in output.lower()
    assert "dark pit" not in output.lower()
    assert result == "east"


def test_room_processes_help_command():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    result, output = run_room_commands(
        room,
        player,
        ["help", "go north"]
    )

    assert "commands:" in output.lower()
    assert "search" in output.lower()
    assert result == "north"


def test_room_processes_hint_command():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    result, output = run_room_commands(
        room,
        player,
        ["hint", "go north"]
    )

    assert "vase" in output.lower()
    assert "break" in output.lower()
    assert result == "north"


def test_room_processes_invalid_command():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    result, output = run_room_commands(
        room,
        player,
        ["dance", "go north"]
    )

    assert "you can't do that here" in output.lower()
    assert result == "north"


def test_room_processes_quit_command():
    player = Player("Ken", 100, "Fine", "0")
    room = Room()

    result, output = run_room_commands(
        room,
        player,
        ["quit", "y"]
    )

    assert result == "quit"
