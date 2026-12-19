
"""Unit tests for the sandpile command-line interface."""

import unittest
from unittest.mock import Mock
from sandpile import Sandpile
from relaxers import StackRelaxer
from sandpile_cli import check_command, runN, reset


class TestSandpileCLI(unittest.TestCase):
    """Test the functionality of the sandpile CLI."""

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

    def test_extra_arguments(self) -> None:
        """Test that extra arguments raise a ValueError."""
        with self.assertRaises(ValueError):
            check_command(["run", "100", "3"], 5, "grid")
        with self.assertRaises(ValueError):
            check_command(["drop", "50", "3"], 5, "grid")


    def test_runN(self) -> None:
        """Test that grains are added and history is recorded."""

        pile = Sandpile.square_grid(1, 1)
        relaxer = StackRelaxer()
        view = Mock()   # replace the view to avoid opening a graphical window

        topplings_history = []
        grains_lost_history = []

        runN(pile, 4, relaxer, view,
            topplings_history, grains_lost_history)

        self.assertEqual(pile.grains_added, 4)
        self.assertEqual(pile.heights, [0])
        self.assertEqual(pile.topplings, 1)
        self.assertEqual(pile.grains_lost, 4)
        self.assertEqual(topplings_history, [0, 0, 0, 1])
        self.assertEqual(grains_lost_history, [0, 0, 0, 4])


    def test_reset(self) -> None:
        """Test that both history lists are cleared."""

        topplings_history = [1, 2, 3]
        grains_lost_history = [0, 2, 4]

        reset(topplings_history, grains_lost_history)

        self.assertEqual(topplings_history, [])
        self.assertEqual(grains_lost_history, [])


if __name__ == "__main__":
    unittest.main()



            






        


