"""Room behavior tests runnable with either unittest or pytest."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from object import Object
from player import Player
from Room3_david_dipalo_gross import LuckyCoin, Room


class TestCasinoRoom(unittest.TestCase):
    def setUp(self):
        self.room = Room()
        self.player = Player("Reviewer", 100, "healthy", 0)

    def run_commands(self, *commands):
        output = io.StringIO()
        with patch("builtins.input", side_effect=commands), redirect_stdout(output):
            result = self.room.enter(self.player)
        return result, output.getvalue()

    def test_entry_updates_current_room_and_describes_casino(self):
        result, output = self.run_commands("go north")
        self.assertEqual(self.player.current_room, 3)
        self.assertEqual(result, "north")
        self.assertIn("The Last Hand", output)
        self.assertIn("lucky coin on the floor", output)
        self.assertIn("Exits: north, east, west", output)

    def test_both_movement_commands_support_every_required_exit(self):
        for command in ("go", "move"):
            for direction in ("north", "east", "west"):
                with self.subTest(command=command, direction=direction):
                    result, _ = self.run_commands(f"{command} {direction}")
                    self.assertEqual(result, direction)

    def test_direction_shortcuts_return_full_direction(self):
        for shortcut, direction in (("n", "north"), ("e", "east"), ("w", "west")):
            with self.subTest(shortcut=shortcut):
                result, _ = self.run_commands(f"move {shortcut}")
                self.assertEqual(result, direction)

    def test_invalid_directions_do_not_exit(self):
        result, output = self.run_commands(
            "go south", "move up", "go down", "go nowhere", "go north"
        )
        self.assertEqual(result, "north")
        self.assertEqual(output.count("You can't go that way."), 4)

    def test_commands_ignore_case_and_extra_whitespace(self):
        result, _ = self.run_commands("  TaKe   LUCKY   COIN  ", "  MOVE   E  ")
        self.assertEqual(result, "east")
        self.assertEqual(self.player.inventory[0].name, "lucky coin")

    def test_look_repeats_description_and_explains_dealer(self):
        _, output = self.run_commands("look", "look dealer", "go north")
        self.assertEqual(output.count("Welcome to The Last Hand"), 2)
        self.assertIn("Use play [number]", output)
        self.assertIn("no cost to play", output)

    def test_look_describes_coin_in_room_and_inventory(self):
        _, output = self.run_commands(
            "look lucky coin", "take lucky coin", "look lucky coin", "go north"
        )
        self.assertEqual(output.count("stamped with a grinning skull"), 2)

    def test_look_accepts_at_and_the_before_dealer_or_item(self):
        for target in ("at dealer", "the dealer", "at the dealer"):
            with self.subTest(target=target):
                _, output = self.run_commands(f"look {target}", "go north")
                self.assertIn("The skeleton dealer taps", output)
                self.assertNotIn("here to examine", output)
        _, output = self.run_commands(
            "look at the lucky coin", "take coin", "look at the coin", "go north"
        )
        self.assertEqual(output.count("stamped with a grinning skull"), 2)

    def test_coin_alias_supports_look_take_use_drop_and_get(self):
        coin = self.room.objects[0]
        _, output = self.run_commands(
            "look coin", "take coin", "get lucky coin", "look coin", "use coin",
            "drop coin", "get coin", "go west"
        )
        self.assertEqual(output.count("stamped with a grinning skull"), 2)
        self.assertIn("already have", output)
        self.assertIn("You flip the lucky coin", output)
        self.assertIn("You drop the lucky coin", output)
        self.assertEqual(self.player.inventory, [coin])
        self.assertEqual(self.room.objects, [])

    def test_exact_item_name_takes_priority_over_coin_alias(self):
        other_coin = Object("coin", "A silver coin.", True, "shiny", True)
        self.room.objects.append(other_coin)
        self.run_commands("take coin", "go north")
        self.assertEqual(self.player.inventory, [other_coin])
        self.assertEqual(len(self.room.objects), 1)
        self.assertIsInstance(self.room.objects[0], LuckyCoin)

    def test_get_and_take_transfer_coin_without_duplicates(self):
        for command in ("get", "take"):
            with self.subTest(command=command):
                self.room = Room()
                self.player.inventory.clear()
                coin = self.room.objects[0]
                _, output = self.run_commands(
                    f"{command} lucky coin", f"{command} lucky coin", "go west"
                )
                self.assertEqual(self.player.inventory, [coin])
                self.assertEqual(self.room.objects, [])
                self.assertIn("already have", output)

    def test_drop_and_retake_preserve_the_same_object(self):
        coin = self.room.objects[0]
        self.run_commands("take lucky coin", "drop lucky coin", "go east")
        self.assertEqual(self.player.inventory, [])
        self.assertEqual(self.room.objects, [coin])
        self.run_commands("get lucky coin", "go west")
        self.assertEqual(self.player.inventory, [coin])
        self.assertEqual(self.room.objects, [])

    def test_can_drop_and_recover_an_item_from_another_room(self):
        foreign_item = LuckyCoin()
        foreign_item.name = "foreign token"
        foreign_item.visible = False
        self.player.inventory.append(foreign_item)
        self.run_commands("drop foreign token", "take foreign token", "go north")
        self.assertIn(foreign_item, self.player.inventory)
        self.assertNotIn(foreign_item, self.room.objects)
        self.assertTrue(foreign_item.visible)

    def test_room_description_stops_listing_collected_coin(self):
        _, output = self.run_commands("take lucky coin", "look", "go north")
        self.assertEqual(output.count("There is a lucky coin on the floor."), 1)

    def test_coin_inherits_object_and_use_changes_no_stats_or_state(self):
        coin = self.room.objects[0]
        self.assertIsInstance(coin, Object)
        _, output = self.run_commands("take lucky coin", "use lucky coin", "go north")
        self.assertIn("You flip the lucky coin", output)
        self.assertEqual(self.player.health, 100)
        self.assertEqual(self.player.score, 0)
        self.assertEqual(self.player.condition, ["healthy"])
        self.assertEqual(coin.state, "tarnished")
        self.assertFalse(self.room.game_won)

    def test_coin_cannot_be_used_unless_carried(self):
        _, output = self.run_commands(
            "use lucky coin", "take lucky coin", "drop lucky coin",
            "use lucky coin", "go north"
        )
        self.assertEqual(output.count("must be carrying"), 2)
        self.assertNotIn("You flip the lucky coin", output)

    def test_incorrect_guesses_provide_clues_without_cost(self):
        _, output = self.run_commands("play 1", "play 6", "play 8", "play 10", "go north")
        self.assertEqual(output.count("Higher."), 2)
        self.assertEqual(output.count("Lower."), 2)
        self.assertEqual(self.player.health, 100)
        self.assertEqual(self.player.score, 0)
        self.assertEqual(self.player.inventory, [])
        self.assertFalse(self.room.game_won)

    def test_correct_guess_adds_ten_points_to_existing_score(self):
        self.player.score = 5
        result, output = self.run_commands("play 7", "go west")
        self.assertEqual(result, "west")
        self.assertEqual(self.player.score, 15)
        self.assertTrue(self.room.game_won)
        self.assertIn("Correct!", output)

    def test_reward_cannot_be_repeated_even_after_reentry(self):
        self.run_commands("play 7", "play 7", "go east")
        self.player.current_room = 13
        _, output = self.run_commands("play 7", "go north")
        self.assertEqual(self.player.score, 10)
        self.assertEqual(self.player.current_room, 3)
        self.assertIn("already won", output)

    def test_invalid_guesses_do_not_change_game_or_player(self):
        for guess in ("", "banana", "7.0", "0", "11", "-1", "7 8"):
            with self.subTest(guess=guess):
                result, output = self.run_commands(f"play {guess}", "go north")
                self.assertEqual(result, "north")
                self.assertIn("1 through 10", output)
                self.assertEqual(self.player.score, 0)
                self.assertEqual(self.player.health, 100)
                self.assertFalse(self.room.game_won)

    def test_every_exit_remains_available_after_winning(self):
        for direction in ("north", "east", "west"):
            with self.subTest(direction=direction):
                result, _ = self.run_commands("play 7", f"go {direction}")
                self.assertEqual(result, direction)

    def test_inventory_and_stats_display_actual_player_data(self):
        _, output = self.run_commands(
            "inventory", "take lucky coin", "inventory", "play 7", "stats", "go north"
        )
        self.assertIn("Your inventory is empty.", output)
        self.assertIn("- lucky coin:", output)
        self.assertIn("Reviewer", output)
        self.assertIn("Current Room: 3", output)
        self.assertIn("Health: 100", output)
        self.assertIn("Score: 10", output)

    def test_both_help_commands_list_standard_and_custom_commands(self):
        for command in ("help", "?"):
            with self.subTest(command=command):
                _, output = self.run_commands(command, "go north")
                for expected in (
                    "go/move", "look", "get/take", "drop", "use", "play",
                    "inventory", "stats", "help/?", "hint", "quit"
                ):
                    self.assertIn(expected, output)

    def test_hint_explains_clues_and_optional_game(self):
        _, output = self.run_commands("hint", "go north")
        self.assertIn("higher/lower", output)
        self.assertIn("Playing is optional", output)
        self.assertIn("all exits", output)

    def test_confirming_quit_prints_stats_and_returns_quit(self):
        for answer in ("y", " Y ", "yes", " YES ", "yep", "yesterday"):
            with self.subTest(answer=answer):
                result, output = self.run_commands("quit", answer)
                self.assertEqual(result, "quit")
                self.assertIn("Current Room: 3", output)
                self.assertIn("Score: 0", output)

    def test_declining_or_invalid_quit_answer_continues_room(self):
        for answer in ("n", " NO ", "", "maybe"):
            with self.subTest(answer=answer):
                result, output = self.run_commands("quit", answer, "go west")
                self.assertEqual(result, "west")
                self.assertNotIn("Score:", output)
                self.assertIn("You stay in The Last Hand.", output)

    def test_blank_unknown_and_missing_argument_commands_are_safe(self):
        result, output = self.run_commands(
            "", "   ", "dance", "go", "move", "get", "take", "drop", "use",
            "play", "go north"
        )
        self.assertEqual(result, "north")
        self.assertIn("Command unavailable", output)
        self.assertIn("Take what?", output)
        self.assertIn("Drop what?", output)
        self.assertIn("Use what?", output)
        self.assertEqual(self.player.score, 0)

    def test_unavailable_items_do_not_change_inventory(self):
        result, output = self.run_commands(
            "look crown", "take crown", "drop crown", "use crown", "go north"
        )
        self.assertEqual(result, "north")
        self.assertIn("no crown here to examine", output)
        self.assertIn("no crown here to take", output)
        self.assertIn("don't have the crown", output)
        self.assertIn("must be carrying the crown", output)
        self.assertEqual(self.player.inventory, [])
        self.assertEqual(len(self.room.objects), 1)

    def test_hidden_and_noncollectible_objects_cannot_be_taken(self):
        coin = self.room.objects[0]
        coin.visible = False
        _, output = self.run_commands("look lucky coin", "take lucky coin", "go north")
        self.assertNotIn(coin.description, output)
        self.assertEqual(self.player.inventory, [])
        coin.visible = True
        coin.can_be_gotten = False
        _, output = self.run_commands("take lucky coin", "go north")
        self.assertIn("cannot be taken", output)
        self.assertEqual(self.room.objects, [coin])
        self.assertEqual(self.player.inventory, [])

    def test_different_room_instances_do_not_share_objects_or_game_state(self):
        self.run_commands("take lucky coin", "play 7", "go north")
        other_room = Room()
        self.assertEqual(len(other_room.objects), 1)
        self.assertIsNot(other_room.objects[0], self.player.inventory[0])
        self.assertFalse(other_room.game_won)


if __name__ == "__main__":
    unittest.main()
