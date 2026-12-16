
""" Unit tests for the Sandpile class. """

import unittest
from unittest.mock import Mock
from sandpile import Sandpile


class TestSandpile(unittest.TestCase):
    """ Test the functionality of the Sandpile class. """

    def test_constructor(self) -> None:
        """ Test that a sandpile is initialized correctly. """
        positions = [(0, 0), (1, 0)]
        neighbours = [(1,), (0,)]
        sink_edges = [1, 2]
        
        pile = Sandpile(positions, neighbours, sink_edges)

        self.assertEqual(pile.size, 2)
        self.assertEqual(pile.positions, positions)
        self.assertEqual(pile.heights, [0, 0])
        self.assertEqual(pile.thresholds, [2, 3])
        self.assertEqual(pile.neighbours, [[1], [0]])
        
        # check that all counters are initially zero
        self.assertEqual(pile.grains_added, 0)
        self.assertEqual(pile.grains_lost, 0)
        self.assertEqual(pile.topplings, 0)


    def test_validate(self) -> None:
        """ Test that the three lists must have the same length. """
        positions = [(0, 0)]
        neighbours = []
        sink_edges = [4]

        with self.assertRaises(ValueError):
            Sandpile(positions, neighbours, sink_edges)


    def test_square_grid(self) -> None:
        """ Test the creation of a rectangular grid """
        pile = Sandpile.square_grid(2, 3)

        self.assertEqual(pile.size, 6)
        self.assertEqual(pile.heights, [0] * 6)
        self.assertEqual(pile.thresholds, [4] * 6)

        # positions are stored as (column, row)
        self.assertEqual(pile.positions, [(0, 0), (1, 0), (2, 0),
                                          (0, 1), (1, 1), (2, 1)])


    def test_invalid_dimensions(self) -> None:
        """ Test that rows and columns must be positive integers. """

        with self.assertRaises(ValueError):
            Sandpile.square_grid(0, 3)

        with self.assertRaises(ValueError):
            Sandpile.square_grid(3, -1)

        with self.assertRaises(ValueError):
            Sandpile.square_grid(2.5, 3)


    def test_single_node_grid(self) -> None:
        """ Test a grid containing only one node. """
        pile = Sandpile.square_grid(1, 1)

        self.assertEqual(pile.size, 1)
        self.assertEqual(pile.positions, [(0, 0)])
        self.assertEqual(pile.heights, [0])
        self.assertEqual(pile.thresholds, [4])
        self.assertEqual(pile.neighbours, [[]])
        self.assertEqual(pile.centre_node, 0)


    def test_random_graph(self) -> None:
        """ Test graph size and reproducibility using the same seed. """
        pile1 = Sandpile.random_graph(10, 4, seed=1)
        pile2 = Sandpile.random_graph(10, 4, seed=1)

        self.assertEqual(pile1.size, 10)
        self.assertEqual(pile2.size, 10)

        # the same seed should produce identical graphs
        self.assertEqual(pile1.positions, pile2.positions)
        self.assertEqual(pile1.neighbours, pile2.neighbours)
        self.assertEqual(pile1.thresholds, pile2.thresholds)


    def test_add_grain(self) -> None:
        """ Test that grains are added to the correct nodes. """
        pile = Sandpile.square_grid(2, 2)

        pile.add_grain(0)
        pile.add_grain(1)
        pile.add_grain(1)

        self.assertEqual(pile.heights, [1, 2, 0, 0])
        self.assertEqual(pile.grains_added, 3)


    def test_relax(self) -> None:
        """ Test relaxation and cumulative counters using a mock relaxer. """

        pile = Sandpile.square_grid(3, 3)

        # mock the relaxer to test Sandpile independently
        relaxer = Mock()
        relaxer.relax.return_value = (5, 2)

        result = pile.relax(relaxer)

        self.assertEqual(result, (5, 2))
        self.assertEqual(pile.topplings, 5)
        self.assertEqual(pile.grains_lost, 2)

        # relax again to test cumulative counters
        relaxer.relax.return_value = (3, 1)

        result = pile.relax(relaxer)

        self.assertEqual(result, (3, 1))
        self.assertEqual(pile.topplings, 8)
        self.assertEqual(pile.grains_lost, 3)
        self.assertEqual(pile.grains_added, 0)
        self.assertEqual(relaxer.relax.call_count, 2)


    def test_is_stable_property(self) -> None:
        """ Test when a sandpile becomes unstable. """
        pile = Sandpile.square_grid(3, 3)

        self.assertTrue(pile.is_stable)

        # add grains below the threshold
        for _ in range(3):
            pile.add_grain(4)

        self.assertTrue(pile.is_stable)

        # add another grain to reach the threshold
        pile.add_grain(4)
        self.assertFalse(pile.is_stable)


    def test_centre_node_property(self) -> None:
        """ Test that the correct centre node is returned. """
        pile1 = Sandpile.square_grid(3, 3)
        pile2 = Sandpile.square_grid(1, 5)

        self.assertEqual(pile1.centre_node, 4)
        self.assertEqual(pile2.centre_node, 2)


        empty_pile = Sandpile([], [], [])   # an empty pile has no centre node

        with self.assertRaises(ValueError):
            empty_pile.centre_node


    def test_neighbours_property(self) -> None:
        """ Test the neighbours of corner, border and centre nodes. """
        pile = Sandpile.square_grid(3, 3)
        neighbours = pile.neighbours

        # check that neighbours is a list of lists
        self.assertIsInstance(neighbours, list)

        for node_neighbours in neighbours:
            self.assertIsInstance(node_neighbours, list)

        # check the neighbours of different types of nodes
        self.assertEqual(sorted(neighbours[0]), [1, 3]) # corner
        self.assertEqual(sorted(neighbours[1]), [0, 2, 4]) # border
        self.assertEqual(sorted(neighbours[4]), [1, 3, 5, 7]) # centre


    def test_read_only_properties(self) -> None:
        """ Test that properties cannot be overwritten. """
        pile = Sandpile.square_grid(2, 2)

        with self.assertRaises(AttributeError):
            pile.size = 10

        with self.assertRaises(AttributeError):
            pile.grains_added = 5

        with self.assertRaises(AttributeError):
            pile.grains_lost = 3

        with self.assertRaises(AttributeError):
            pile.topplings = 7

        with self.assertRaises(AttributeError):
            pile.is_stable = False

        with self.assertRaises(AttributeError):
            pile.centre_node = 1

        with self.assertRaises(AttributeError):
            pile.heights = []

        with self.assertRaises(AttributeError):
            pile.positions = []

        with self.assertRaises(AttributeError):
            pile.thresholds = []

        with self.assertRaises(AttributeError):
            pile.neighbours = []

        with self.assertRaises(AttributeError):
            pile.nodes = []


    def test_independent_lists(self) -> None:
        """ Test that changing returned lists does not change the pile. """
        pile = Sandpile.square_grid(2, 2)

        heights = pile.heights
        heights.clear()
        self.assertEqual(pile.heights, [0, 0, 0, 0])

        positions = pile.positions
        positions.clear()
        self.assertEqual(pile.positions, [(0, 0), (1, 0),
                                          (0, 1), (1, 1)])

        thresholds = pile.thresholds
        thresholds.clear()
        self.assertEqual(pile.thresholds, [4, 4, 4, 4])

        # clear the inner list containing the neighbours of node 0
        neighbours = pile.neighbours
        neighbours[0].clear()
        self.assertEqual(sorted(pile.neighbours[0]), [1, 2])

        # clear the outer list containing all neighbour lists
        neighbours.clear()
        self.assertEqual(len(pile.neighbours), 4)


if __name__ == "__main__":
    unittest.main()