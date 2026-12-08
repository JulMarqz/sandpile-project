import unittest

from relaxers import ScanRelaxer, StackRelaxer
from sandpile import Sandpile


class TestScanRelaxer(unittest.TestCase):

    def test_relax(self):
        """Test that ScanRelaxer stabilizes the sandpile."""
        ...

    def test_already_stable(self):
        """Test relaxation of an already stable sandpile."""
        ...


class TestStackRelaxer(unittest.TestCase):

    def test_relax(self):
        """Test that StackRelaxer stabilizes the sandpile."""
        ...

    def test_already_stable(self):
        """Test relaxation of an already stable sandpile."""
        ...


class TestRelaxers(unittest.TestCase):

    def test_same_heights(self):
        """Test that both relaxers produce the same final heights."""
        ...

    def test_same_topplings(self):
        """Test that both relaxers perform the same number of topplings."""
        ...

    def test_same_grains_lost(self):
        """Test that both relaxers lose the same number of grains."""
        ...


if __name__ == "__main__":
    unittest.main()