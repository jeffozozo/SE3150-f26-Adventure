import builtins

import pytest

from player import Player
from Room14_austin_sundloff import Room


# ---------------------------------------------------------------------------
# Fixtures and helpers
# ---------------------------------------------------------------------------

@pytest.fixture
def room():
    return Room()


@pytest.fixture
def player():
    return Player(name="Tester", health=100, condition="healthy", current_room=0)


def feed_input(monkeypatch, commands):
    """Fake user: each call to input() returns the next command in the list."""
    answers = iter(commands)
    monkeypatch.setattr(builtins, "input", lambda prompt="": next(answers))


# Number of warnings = number of narrator lines. The next look kills the player.
WARNINGS = len(Room.NARRATOR_LINES)


def look_at_hole(room, player, times):
    """Look at the hole several times and return the last result."""
    result = None
    for _ in range(times):
        result = room.process_command("look at hole", player)
    return result


# ---------------------------------------------------------------------------
# The hole
# ---------------------------------------------------------------------------

def test_there_are_seven_warnings():
    assert WARNINGS == 7


def test_warnings_keep_player_in_room_and_alive(room, player):
    for _ in range(WARNINGS):
        assert room.process_command("look at hole", player) is None
    assert player.is_alive()
    assert player.health == 100


def test_each_look_prints_the_next_narrator_line(room, player, capsys):
    for line in Room.NARRATOR_LINES:
        room.process_command("look at hole", player)
        out = capsys.readouterr().out
        # textwrap may split the line, so compare with all whitespace removed
        assert "".join(line.split()) in "".join(out.split())


def test_last_look_kills_player(room, player, capsys):
    result = look_at_hole(room, player, WARNINGS + 1)
    assert result == "down"
    assert result in room.exits          # Adventure.py only accepts mapped exits
    assert not player.is_alive()
    assert player.health == 0
    assert "WOWIE ZOWIE" in capsys.readouterr().out


def test_death_adds_condition(room, player):
    look_at_hole(room, player, WARNINGS + 1)
    assert len(player.condition) == 2    # "healthy" plus the hole condition
    assert "hole" in player.condition[-1]


def test_one_look_short_of_death_is_still_alive(room, player):
    look_at_hole(room, player, WARNINGS)
    assert player.is_alive()


@pytest.mark.parametrize("command", ["look at hole", "look hole", "look into the hole", "LOOK AT HOLE"])
def test_ways_of_looking_at_hole_count(room, player, command):
    room.process_command(command, player)
    assert room.hole_attempts == 1


@pytest.mark.parametrize("command", ["jump in hole", "enter hole", "go hole"])
def test_jumping_does_not_count(room, player, command):
    room.process_command(command, player)
    assert room.hole_attempts == 0
    assert player.is_alive()


def test_narrator_lines_are_not_too_long(room, player, capsys):
    look_at_hole(room, player, WARNINGS)
    for line in capsys.readouterr().out.splitlines():
        assert len(line) <= 72               # "> " prompt + 70 wrapped characters


def test_whole_scenario_through_enter(room, player, monkeypatch):
    feed_input(monkeypatch, ["look at hole"] * (WARNINGS + 1))
    assert room.enter(player) == "down"
    assert not player.is_alive()


def test_attempts_are_per_room():
    first, second = Room(), Room()
    first.process_command("look at hole", Player("A", 100, "healthy", 0))
    assert second.hole_attempts == 0


# ---------------------------------------------------------------------------
# Exits
# ---------------------------------------------------------------------------

def test_exits_match_map(room):
    assert sorted(room.exits) == ["down", "south", "up", "west"]


@pytest.mark.parametrize("command, expected", [
    ("go south", "south"), ("go west", "west"), ("go up", "up"), ("go down", "down"),
    ("move south", "south"), ("go s", "south"), ("go w", "west"), ("go u", "up"), ("go d", "down"),
])
def test_valid_exits(room, player, command, expected):
    assert room.process_command(command, player) == expected
    assert player.is_alive()


@pytest.mark.parametrize("command", ["go north", "go east", "go", "move sideways"])
def test_invalid_exits_stay_in_room(room, player, command, capsys):
    assert room.process_command(command, player) is None
    assert "cannot go that way" in capsys.readouterr().out


def test_enter_sets_current_room(room, player, monkeypatch):
    feed_input(monkeypatch, ["go west"])
    room.enter(player)
    assert player.current_room == 14


def test_enter_returns_direction_after_bad_commands(room, player, monkeypatch):
    feed_input(monkeypatch, ["", "dance", "go north", "go up"])
    assert room.enter(player) == "up"


# ---------------------------------------------------------------------------
# Objects: get / drop / use / look / inventory
# ---------------------------------------------------------------------------

def test_take_pebble(room, player):
    room.process_command("take pebble", player)
    assert player.has_item("pebble")
    assert room.find_in_room("pebble") is None


def test_get_is_same_as_take(room, player):
    room.process_command("get pebble", player)
    assert player.has_item("pebble")


def test_take_missing_item(room, player, capsys):
    room.process_command("take sword", player)
    assert "no sword" in capsys.readouterr().out


def test_drop_puts_item_back_in_room(room, player):
    room.process_command("take pebble", player)
    room.process_command("drop pebble", player)
    assert not player.has_item("pebble")
    assert room.find_in_room("pebble") is not None


def test_can_pick_up_dropped_item_again(room, player):
    room.process_command("take pebble", player)
    room.process_command("drop pebble", player)
    room.process_command("take pebble", player)
    assert player.has_item("pebble")


def test_drop_item_you_dont_have(room, player, capsys):
    room.process_command("drop pebble", player)
    assert "don't have" in capsys.readouterr().out


def test_objects_not_shared_between_rooms():
    first, second = Room(), Room()
    first.objects.clear()
    assert len(second.objects) == 1


def test_use_pebble(room, player, capsys):
    room.process_command("take pebble", player)
    room.process_command("use pebble", player)
    assert "toss the pebble" in capsys.readouterr().out


def test_use_unknown(room, player, capsys):
    room.process_command("use sword", player)
    assert "cannot use" in capsys.readouterr().out


def test_look_at_pebble(room, player, capsys):
    room.process_command("look pebble", player)
    assert "pebble" in capsys.readouterr().out


def test_look_unknown(room, player, capsys):
    room.process_command("look dragon", player)
    assert "nothing like dragon" in capsys.readouterr().out


def test_inventory(room, player, capsys):
    room.process_command("take pebble", player)
    room.process_command("inventory", player)
    assert "pebble" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Look / help / hint / stats / unknown
# ---------------------------------------------------------------------------

def test_look_describes_room_and_exits(room, player, capsys):
    room.process_command("look", player)
    out = capsys.readouterr().out
    for word in ["hole", "WEST", "SOUTH", "UP", "DOWN"]:
        assert word in out


def test_help(room, player, capsys):
    room.process_command("help", player)
    out = capsys.readouterr().out
    assert "Commands" in out and "Exits" in out


def test_question_mark_is_help(room, player, capsys):
    room.process_command("?", player)
    assert "Commands" in capsys.readouterr().out


def test_hint(room, player, capsys):
    room.process_command("hint", player)
    assert "hole" in capsys.readouterr().out


def test_stats(room, player, monkeypatch, capsys):
    feed_input(monkeypatch, ["stats", "go west"])
    room.enter(player)
    assert "Current Room: 14" in capsys.readouterr().out


def test_unknown_command(room, player, capsys):
    assert room.process_command("dance", player) is None
    assert "help" in capsys.readouterr().out


def test_blank_command(room, player):
    assert room.process_command("   ", player) is None


# ---------------------------------------------------------------------------
# Quit
# ---------------------------------------------------------------------------

def test_quit_yes(room, player, monkeypatch, capsys):
    feed_input(monkeypatch, ["quit", "y"])
    assert room.enter(player) == "quit"
    assert "Health" in capsys.readouterr().out


def test_quit_no_keeps_playing(room, player, monkeypatch):
    feed_input(monkeypatch, ["quit", "n", "go south"])
    assert room.enter(player) == "south"
