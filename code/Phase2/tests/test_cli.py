#test_sandpile_cli
"""Unit tests for the sandpile command-line interface (CLI)."""
import unittest 
from sandpile_cli import check_command


class TestSandpileCLI(unittest.TestCase):
    """Test command validation in the sandpile CLI."""
    def test_valid_commands(self) -> None:
        """Test that valid commands are accepted without raising exceptions."""
        self.assertIsNone(check_command(["run", "100"], 5, "grid"))
        self.assertIsNone(check_command(["drop", "50"], 5, "grid"))
        self.assertIsNone(check_command(["drop", "50", "3"], 5, "random graph"))
        self.assertIsNone(check_command(["help"], 5, "grid"))
        self.assertIsNone(check_command(["history"], 5, "grid"))
        self.assertIsNone(check_command(["reset"], 5, "grid"))
        self.assertIsNone(check_command(["quit"], 5, "grid"))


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

    def test_extra_arguments(self) -> None:
        """Test that extra arguments raise a ValueError."""
        with self.assertRaises(ValueError):
            check_command(["run", "100", "3"], 5, "grid")
        with self.assertRaises(ValueError):
            check_command(["drop", "50", "3"], 5, "grid")











            






        


