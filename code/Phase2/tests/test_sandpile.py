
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

        # check that all counters are initially zero
        self.assertEqual(pile.grains_added, 0)
        self.assertEqual(pile.grains_lost, 0)
        self.assertEqual(pile.topplings, 0)


    def test_invalid_list_lengths(self) -> None:
        """ Test that lists of different lengths raise a ValueError. """

        positions = [(0, 0)]
        neighbours = []
        sink_edges = [4]

        with self.assertRaises(ValueError):
            Sandpile(positions, neighbours, sink_edges)


    def test_square_grid(self) -> None:
        """ Test that a rectangular grid is created correctly. """

        pile = Sandpile.square_grid(2, 3)

        self.assertEqual(pile.size, 6)
        self.assertEqual(pile.heights, [0] * 6)
        self.assertEqual(pile.thresholds, [4] * 6)

        # positions are stored as (column, row)
        self.assertEqual(pile.positions, [
            (0, 0), (1, 0), (2, 0),
            (0, 1), (1, 1), (2, 1)
        ])


    def test_invalid_dimensions(self) -> None:
        """ Test that invalid grid dimensions raise a ValueError. """

        # zero dimensions
        with self.assertRaises(ValueError):
            Sandpile.square_grid(0, 3)

        with self.assertRaises(ValueError):
            Sandpile.square_grid(3, 0)

        # negative dimensions
        with self.assertRaises(ValueError):
            Sandpile.square_grid(-1, 3)

        with self.assertRaises(ValueError):
            Sandpile.square_grid(3, -1)

        # non-integer dimensions
        with self.assertRaises(ValueError):
            Sandpile.square_grid(2.5, 3)

        with self.assertRaises(ValueError):
            Sandpile.square_grid(3, 2.5)


    def test_neighbours(self) -> None:
        """ Test the neighbours of corner, edge and centre nodes. """

        pile = Sandpile.square_grid(3, 3)
        neighbours = pile.neighbours

        self.assertIsInstance(neighbours[0], list)

        # sort the neighbours since their order does not matter
        self.assertEqual(sorted(neighbours[0]), [1, 3]) # corner
        self.assertEqual(sorted(neighbours[1]), [0, 2, 4]) # edge
        self.assertEqual(sorted(neighbours[4]), [1, 3, 5, 7]) # centre


        # changing the returned list should not affect the pile
        neighbours[0].append(99)
        self.assertEqual(sorted(pile.neighbours[0]), [1, 3])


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

        pile1 = Sandpile.random_graph(10, 4.0, 42)
        pile2 = Sandpile.random_graph(10, 4.0, 42)

        self.assertEqual(pile1.size, 10)
        self.assertEqual(pile2.size, 10)

        # the same seed should produce identical graphs
        self.assertEqual(pile1.positions, pile2.positions)
        self.assertEqual(pile1.neighbours, pile2.neighbours)
        self.assertEqual(pile1.thresholds, pile2.thresholds)


    def test_add_grain(self) -> None:
        """ Test that grains are added to the correct nodes and counted. """

        pile = Sandpile.square_grid(2, 2)

        pile.add_grain(0)
        pile.add_grain(1)
        pile.add_grain(1)

        self.assertEqual(pile.heights, [1, 2, 0, 0])
        self.assertEqual(pile.grains_added, 3)

        # test invalid node indices
        with self.assertRaises(IndexError):
            pile.add_grain(-1)

        with self.assertRaises(IndexError):
            pile.add_grain(4)

        # invalid indices should not change the pile
        self.assertEqual(pile.heights, [1, 2, 0, 0])
        self.assertEqual(pile.grains_added, 3)


    def test_stability(self) -> None:
        """ Test whether the sandpile is stable or unstable. """

        pile = Sandpile.square_grid(3, 3)

        self.assertTrue(pile.is_stable)

        # add grains below the threshold
        for _ in range(3):
            pile.add_grain(4)

        self.assertTrue(pile.is_stable)

        # add another grain to reach the threshold
        pile.add_grain(4)

        self.assertFalse(pile.is_stable)


    def test_centre_node(self) -> None:
        """ Test that the node closest to the centre is returned. """

        pile1 = Sandpile.square_grid(3, 3)
        pile2 = Sandpile.square_grid(1, 5)

        self.assertEqual(pile1.centre_node, 4)
        self.assertEqual(pile2.centre_node, 2)

        # an empty pile has no centre node
        empty_pile = Sandpile([], [], [])

        with self.assertRaises(ValueError):
            empty_pile.centre_node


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


#Unittest.docx s. 13-14: 
    def test_read_only_properties(self) -> None:
        """ Test that read-only properties cannot be set. """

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
            pile.positions = [(0, 0), (1, 0)]

        with self.assertRaises(AttributeError):
            pile.heights = [1, 2, 3, 4]

        with self.assertRaises(AttributeError):
            pile.thresholds = [2, 3, 4, 5]

        with self.assertRaises(AttributeError):
            pile.neighbours = [[1], [0], [3], [2]]

    # Unittest.docx, pp. 8-9; Phase2_2026.pdf, p. 5, section 3.4
    def test_independent_lists(self) -> None:
        """ Test that modifying the returned lists does not affect the pile. """

        pile = Sandpile.square_grid(2, 2)

        # modify the returned positions list
        positions = pile.positions
        positions.append((99, 99))
        self.assertEqual(pile.positions, [(0, 0), (1, 0), (0, 1), (1, 1)])

        # modify the returned heights list
        heights = pile.heights
        heights[0] = 99
        self.assertEqual(pile.heights, [0, 0, 0, 0])

        # modify the returned thresholds list
        thresholds = pile.thresholds
        thresholds[0] = 99
        self.assertEqual(pile.thresholds, [4, 4, 4, 4])

        # modify the returned neighbours list
        neighbours = pile.neighbours
        neighbours.append([99])
        self.assertEqual(len(pile.neighbours), 4)



if __name__ == "__main__":
    unittest.main()
    