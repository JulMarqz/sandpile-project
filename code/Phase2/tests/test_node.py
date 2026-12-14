# test_node.py
"""Unit tests for the Node class in the Abelian sandpile model."""
import unittest
from node import Node
class TestNode(unittest.TestCase): 
   
    """Test the functionality of the Node class."""
    def test_initialization(self) -> None:
        """Test that a Node is initialized correctly."""

        n = Node((0, 0), (1, 2), 1)
        self.assertEqual(n.position, (0, 0))
        self.assertEqual(n.neighbours, (1, 2))
        self.assertEqual(n.sink_edges, 1)
        self.assertEqual(n.height, 0)
        
    def test_negative_sink_edges(self) -> None:
        """Test that negative sink edges raise a ValueError."""
        with self.assertRaises(ValueError):
            Node((0, 0), (1, 2), -1)


    def test_no_edges(self) -> None:
        """Test that a Node with no edges raises a ValueError."""
        with self.assertRaises(ValueError):
            Node((0, 0), (), 0)


    def test_threshold(self) -> None:
        """Test that the threshold is calculated correctly."""
        n = Node((0, 0), (1, 2), 1)
        self.assertEqual(n.threshold, 3)  # 2 neighbours + 1 sink edge
        n = Node((0, 0), (1, 2, 3, 4), 0)
        self.assertEqual(n.threshold, 4)


    def test_is_unstable(self) -> None:
        """Test that is_unstable returns True when height >= threshold."""
        n = Node((0, 0), (1, 2), 1)
        self.assertFalse(n.is_unstable)
        n.add_grain()
        n.add_grain()
        self.assertFalse(n.is_unstable)
        n.add_grain()
        self.assertTrue(n.is_unstable)
        n.add_grain()
        self.assertTrue(n.is_unstable)
       

  
    def test_add_grain(self) -> None:
        """Test that add_grain increases the height by 1."""
        n = Node((0, 0), (1, 2), 1)
        self.assertEqual(n.height, 0)
        n.add_grain()
        self.assertEqual(n.height, 1)
        n.add_grain()
        self.assertEqual(n.height, 2)

   
    def test_topple(self) -> None:
        """Test that topple decreases the height by threshold and returns the number of grains lost."""
        n = Node((0, 0), (1, 2), 1)
        n.add_grain()
        n.add_grain()
        n.add_grain()  # Now height is 3, which is equal to threshold
        self.assertTrue(n.is_unstable)
        grains_lost = n.topple()
        self.assertEqual(grains_lost, 1)  # Should return the number of sink edges
        self.assertEqual(n.height, 0)  # Height should be reduced by threshold (3)
        n = Node((0, 0), (1, 2, 3), 2)
        n.add_grain()
        n.add_grain()
        n.add_grain()
        n.add_grain()  
        n.add_grain() 
        n.add_grain() # Now height is 6, which is greater than threshold
        self.assertTrue(n.is_unstable)
        grains_lost = n.topple()
        self.assertEqual(grains_lost, 2)  # Should return the number of grains_lost
        self.assertEqual(n.height, 1)  # Height should be reduced by threshold (5)

   
    def test_read_only_properties(self) -> None:
        """Test that height, threshold, and is_unstable are read-only properties."""
        n = Node((0, 0), (1, 2), 1)
        with self.assertRaises(AttributeError):
            n.height = 5
        with self.assertRaises(AttributeError):
            n.threshold = 5
        with self.assertRaises(AttributeError):
            n.is_unstable = True