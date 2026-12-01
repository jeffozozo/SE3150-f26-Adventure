from player import Player
from Room7_waylon_gray import Room


# Helper to create a fresh test player
def make_player():
    return Player("Waylon", 100, "healthy", 0)


# Check that entering sets current_room to 7 and returns exit
def test_enter(monkeypatch):
    room = Room()
    player = make_player()
    monkeypatch.setattr("builtins.input", lambda _: "go south")
    assert room.enter(player) == "south"
    assert player.current_room == 7


# Check valid and blocked exits
def test_exits():
    room = Room()
    player = make_player()
    assert room.handle_command("go south", player) == "south"
    assert room.handle_command("move west", player) == "west"
    assert room.handle_command("go north", player) is None
    assert room.handle_command("go up", player) is None


# Check that oiling and using the pulley unlocks the up exit
def test_puzzle():
    room = Room()
    player = make_player()
    room.handle_command("get oil can", player)
    room.handle_command("use oil can", player)
    room.handle_command("use pulley", player)
    assert room.ladder_lowered is True
    assert player.score == 10
    assert room.handle_command("go up", player) == "up"

    room.handle_command("use pulley", player)
    assert player.score == 10



# Check picking up and dropping items
def test_items():
    room = Room()
    player = make_player()
    room.handle_command("take pulley", player)
    assert not player.has_item("pulley")
    room.handle_command("get oil can", player)
    assert player.has_item("oil can")
    room.handle_command("drop oil can", player)
    assert not player.has_item("oil can")


# Check standard info commands
def test_commands(capsys):
    room = Room()
    player = make_player()
    room.handle_command("look", player)
    assert "cistern" in capsys.readouterr().out.lower()
    room.handle_command("inventory", player)
    assert "empty" in capsys.readouterr().out.lower()
    room.handle_command("stats", player)
    assert "Health: 100" in capsys.readouterr().out
    room.handle_command("help", player)
    assert "Commands:" in capsys.readouterr().out
    room.handle_command("hint", player)
    assert "pulley" in capsys.readouterr().out.lower()
    room.handle_command("look pulley", player)
    assert "pulley" in capsys.readouterr().out.lower()
    room.handle_command("?", player)
    assert "Commands:" in capsys.readouterr().out
    


# Check quit confirmation
def test_quit(monkeypatch):
    room = Room()
    player = make_player()
    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert room.handle_command("quit", player) is None
    monkeypatch.setattr("builtins.input", lambda _: "y")
    assert room.handle_command("quit", player) == "quit"