import unittest

from node import Node
from relaxers import ScanRelaxer, StackRelaxer
from sandpile import Sandpile


class TestScanRelaxer(unittest.TestCase):

    def test_already_stable(self):
        """Test that it is already stable, doesn't topple anything """
        nodes = [Node((0, 0), (1,), 3), Node((1, 0), (0,), 3)] 
        nodes[0].add_grain()
        nodes[1].add_grain()
        self.assertEqual(ScanRelaxer().relax(nodes), (0,0))

    def test_topple_middle(self):
        """ Test the middle node (no lost grains) """
        nodes = [Node((0, 0), (3, 1), 2), Node((1, 0), (4, 0, 2), 1), Node((2, 0), (5, 1), 2),
                 Node((0, 1), (0, 6, 4), 1), Node((1, 1), (1, 7, 3, 5), 0), Node((2, 1), (2, 8, 4), 1),
                 Node((0, 2), (3, 7), 2), Node((1, 2), (4, 6, 8), 1), Node((2, 2), (5, 7), 2)]
        [nodes[4].add_grain() for i in range(5)] 
        self.assertEqual(ScanRelaxer().relax(nodes), (1, 0))
        

    def test_topple_corner(self):
        """ Test a corner node """
        nodes = [Node((0, 0), (1, 2), 2), Node((1, 0), (0, 3), 2),
                 Node((0, 1), (0, 3), 2), Node((1, 1), (1, 2), 2)]
        [nodes[0].add_grain() for i in range(5)] 
        self.assertEqual(ScanRelaxer().relax(nodes), (1, 2))

    def test_topple_border(self):
        """ Test a borner node """
        nodes = [Node((0, 0), (3, 1), 2), Node((1, 0), (0, 2, 4), 1), Node((2, 0), (5, 1), 2),
                Node((0, 1), (0, 4), 2), Node((1, 1), (1, 3, 5), 1), Node((2, 1), (4, 2), 2)]
        [nodes[3].add_grain() for i in range(5)] 
        self.assertEqual(ScanRelaxer().relax(nodes), (1, 1))


    def test_topple_several(self):
        """ Test multiple topples """
        nodes = [Node((0, 0), (1, 2), 2), Node((1, 0), (0, 3), 2),
                 Node((0, 1), (0, 3), 2), Node((1, 1), (1, 2), 2)]
        [nodes[0].add_grain() for i in range(8)] 
        self.assertEqual(ScanRelaxer().relax(nodes), (2, 4))


class TestStackRelaxer(unittest.TestCase):

    def test_already_stable(self):
        """Test that it is already stable, doesn't topple anything """
        nodes = [Node((0, 0), (1,), 3), Node((1, 0), (0,), 3)] 
        nodes[0].add_grain()
        nodes[1].add_grain()
        self.assertEqual(StackRelaxer().relax(nodes), (0,0))

    def test_topple_middle(self):
        """ Test the middle node (no lost grains) """
        nodes = [Node((0, 0), (3, 1), 2), Node((1, 0), (4, 0, 2), 1), Node((2, 0), (5, 1), 2),
                 Node((0, 1), (0, 6, 4), 1), Node((1, 1), (1, 7, 3, 5), 0), Node((2, 1), (2, 8, 4), 1),
                 Node((0, 2), (3, 7), 2), Node((1, 2), (4, 6, 8), 1), Node((2, 2), (5, 7), 2)]
        [nodes[4].add_grain() for i in range(5)] 
        self.assertEqual(StackRelaxer().relax(nodes), (1, 0))

    def test_topple_corner(self):
        """ Test a corner node """
        nodes = [Node((0, 0), (1, 2), 2), Node((1, 0), (0, 3), 2),
                 Node((0, 1), (0, 3), 2), Node((1, 1), (1, 2), 2)]
        [nodes[0].add_grain() for i in range(5)] 
        self.assertEqual(StackRelaxer().relax(nodes), (1, 2))

    def test_topple_border(self):
        """ Test a borner node """
        nodes = [Node((0, 0), (3, 1), 2), Node((1, 0), (0, 2, 4), 1), Node((2, 0), (5, 1), 2),
                Node((0, 1), (0, 4), 2), Node((1, 1), (1, 3, 5), 1), Node((2, 1), (4, 2), 2)]
        [nodes[3].add_grain() for i in range(5)]
        self.assertEqual(StackRelaxer().relax(nodes), (1, 1))


    def test_topple_several(self):
        """ Test multiple topples """
        nodes = [Node((0, 0), (1, 2), 2), Node((1, 0), (0, 3), 2),
                 Node((0, 1), (0, 3), 2), Node((1, 1), (1, 2), 2)]
        [nodes[0].add_grain() for i in range(8)]
        self.assertEqual(StackRelaxer().relax(nodes), (2, 4))


def make_pile() -> Sandpile:
    """Return a 5 x 5 grid with 50 grains on the centre node."""
    pile = Sandpile.square_grid(5, 5)
    [pile.add_grain(pile.centre_node) for i in range(50)]
    return pile


class TestRelaxers(unittest.TestCase):

    def test_same_heights(self):
        """Test that both relaxers produce the same final heights."""
        scan_pile = make_pile()
        stack_pile = make_pile()
        scan_pile.relax(ScanRelaxer())
        stack_pile.relax(StackRelaxer())
        self.assertEqual(scan_pile.heights, stack_pile.heights)

    def test_same_topplings(self):
        """Test that both relaxers perform the same number of topplings."""
        scan_pile = make_pile()
        stack_pile = make_pile()
        number_of_topplings_scan = scan_pile.relax(ScanRelaxer())[0]
        number_of_topplings_stack  = stack_pile.relax(ScanRelaxer())[0]
        self.assertEqual(number_of_topplings_scan, number_of_topplings_stack)

    def test_same_lost_grains(self):
        """Test that both relaxers perform the same number of topplings."""
        scan_pile = make_pile()
        stack_pile = make_pile()
        number_of_lost_grains_scan = scan_pile.relax(ScanRelaxer())[1]
        number_of_lost_grains_stack  = stack_pile.relax(ScanRelaxer())[1]
        self.assertEqual(number_of_lost_grains_scan, number_of_lost_grains_stack)



if __name__ == "__main__":
    unittest.main()