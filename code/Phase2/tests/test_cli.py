
"""Unit tests for the sandpile command-line interface."""

import unittest
from unittest.mock import Mock, patch
from sandpile import Sandpile
from relaxers import StackRelaxer, ScanRelaxer
from sandpile_cli import (check_command, runN, dropN, dropN_NODE,
    clear_history, ask_pile_type, ask_relaxer, ask_float)


class TestSandpileCLI(unittest.TestCase):
    """Test the functionality of the sandpile CLI."""

# command validation
    def test_valid_commands(self) -> None:
        """Test that valid commands are accepted without raising exceptions."""
        self.assertIsNone(check_command(["run", "100"], 5, "grid"))
        self.assertIsNone(check_command(["drop", "50"], 5, "grid"))
        self.assertIsNone(check_command(["drop", "50", "3"], 5, "random graph"))
        self.assertIsNone(check_command(["help"], 5, "grid"))
        self.assertIsNone(check_command(["history"], 5, "grid"))
        self.assertIsNone(check_command(["reset"], 5, "grid"))
        self.assertIsNone(check_command(["quit"], 5, "grid"))
        
        # boundary value testing
        self.assertIsNone(check_command(["drop", "50", "0"], 5, "random graph"))
        self.assertIsNone(check_command(["drop", "50", "4"], 5, "random graph"))

    def test_invalid_commands(self) -> None:
        """Test that invalid commands raise a ValueError."""
        with self.assertRaises(ValueError): 
            check_command(["Hello"], 5, "grid")
        with self.assertRaises(ValueError):
            check_command([], 5, "grid")

    def test_missing_arguments(self) -> None:
        """Test that missing arguments raise a ValueError."""
        with self.assertRaises(ValueError):
            check_command(["run"], 5, "grid")
        with self.assertRaises(ValueError):
            check_command(["drop"], 5, "grid")
        with self.assertRaises(ValueError):
            check_command(["drop", "50"], 5, "random graph")

    def test_extra_arguments(self) -> None:
        """Test that extra arguments raise a ValueError."""
        with self.assertRaises(ValueError):
            check_command(["run", "100", "3"], 5, "grid")
        with self.assertRaises(ValueError):
            check_command(["drop", "50", "3"], 5, "grid")
        with self.assertRaises(ValueError):
            check_command(["help", "10"], 5, "grid")

    def test_invalid_values(self) -> None:
        """Test that invalid values raise a ValueError."""
        with self.assertRaises(ValueError):
            check_command(["run", "abc"], 5, "grid")
        with self.assertRaises(ValueError):
            check_command(["run", "0"], 5, "grid")
        with self.assertRaises(ValueError):
            check_command(["drop", "-5"], 5, "grid")

    def test_invalid_node_indices(self) -> None:
        """Test that invalid node indices raise a ValueError."""
        with self.assertRaises(ValueError):
            check_command(["drop", "50", "-1"], 5, "random graph")
        with self.assertRaises(ValueError):
            check_command(["drop", "50", "5"], 5, "random graph")
        with self.assertRaises(ValueError):
            check_command(["drop", "50", "abc"], 5, "random graph")


# user input and selection
    def test_ask_pile_type(self) -> None:
        """Test that invalid input is rejected before valid input."""

        # simulate invalid input followed by valid input with whitespace.
        keyboard = Mock(side_effect=["invalid", " GRID "])
        with patch("builtins.input", keyboard), patch("builtins.print"):
            result = ask_pile_type()
        self.assertEqual(result, "grid")
        self.assertEqual(keyboard.call_count, 2)

    def test_ask_float(self) -> None:
        """Test that invalid and non-finite numbers are rejected."""

        # simulate invalid inputs followed by a valid finite number.
        keyboard = Mock(side_effect=["abc", "nan", "inf", "2.5"])
        with patch("builtins.input", keyboard), patch("builtins.print"):
            result = ask_float("mean number of neighbours")
        self.assertEqual(result, 2.5)
        self.assertEqual(keyboard.call_count, 4)

    def test_default_relaxer(self) -> None:
        """Test that StackRelaxer is selected by default."""
        with patch("builtins.input", return_value=""), patch("builtins.print"):
            relaxer = ask_relaxer()
        self.assertIsInstance(relaxer, StackRelaxer)

    def test_scan_relaxer(self) -> None:
        """Test that ScanRelaxer can be selected."""
        with patch("builtins.input", return_value="scan"), patch("builtins.print"):
            relaxer = ask_relaxer()
        self.assertIsInstance(relaxer, ScanRelaxer)


# simulation commands
    def test_runN(self) -> None:
        """Test that grains are added and history is recorded."""

        # a 1 x 1 grid ensures that all grains are added to the same node.
        pile = Sandpile.square_grid(1, 1)
        relaxer = StackRelaxer()
        view = Mock()   # avoid opening a graphical window.
        topplings_history = []
        grains_lost_history = []
        runN(pile, 4, relaxer, view,
            topplings_history, grains_lost_history)

        # the fourth grain triggers one toppling and four lost grains.
        self.assertEqual(pile.grains_added, 4)
        self.assertEqual(pile.heights, [0])
        self.assertEqual(pile.topplings, 1)
        self.assertEqual(pile.grains_lost, 4)
        self.assertEqual(topplings_history, [0, 0, 0, 1])
        self.assertEqual(grains_lost_history, [0, 0, 0, 4])

    def test_dropN(self) -> None:
        """Test that grains are added to the centre node.""" 
        pile = Sandpile.square_grid(3, 3)
        relaxer = StackRelaxer()
        view = Mock()
        topplings_history = []
        grains_lost_history = []

        # add three grains to the centre node without triggering a toppling.
        dropN(pile, 3, relaxer, view,
              topplings_history, grains_lost_history)

        self.assertEqual(pile.grains_added, 3)
        self.assertEqual(pile.heights, [0, 0, 0, 0, 3, 0, 0, 0, 0])
        self.assertEqual(topplings_history, [0, 0, 0])
        self.assertEqual(grains_lost_history, [0, 0, 0])

    def test_dropN_Node(self) -> None:
        """Test that grains are added to the specified node."""
        pile = Sandpile.square_grid(2, 2)
        relaxer = StackRelaxer()
        view = Mock()
        topplings_history = []
        grains_lost_history = []
        dropN_NODE(pile, 3, 2, relaxer, view,
                   topplings_history, grains_lost_history)

        self.assertEqual(pile.grains_added, 3)
        self.assertEqual(pile.heights, [0, 0, 3, 0])
        self.assertEqual(topplings_history, [0, 0, 0])
        self.assertEqual(grains_lost_history, [0, 0, 0])


# history
    def test_clear_history(self) -> None:
        """Test that both history lists are cleared."""
        topplings_history = [1, 2, 3]
        grains_lost_history = [0, 2, 4]
        clear_history(topplings_history, grains_lost_history)
        self.assertEqual(topplings_history, [])
        self.assertEqual(grains_lost_history, [])


if __name__ == "__main__":
    unittest.main()



            






        


