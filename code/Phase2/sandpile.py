
from node import Node
from relaxers import Relaxer

class Sandpile:

    def __init__(self, positions, neighbours, sink_edges):
        self._positions = positions
        self._neigbours = neighbours
        self._sink_edges = sink_edges
        ...

    @classmethod
    def square_grid(cls, rows, columns):
        """Create the grid: node r*C + c has position (c, r)"""
        ...

    @classmethod
    def random_graph(cls, size, mean_degree, seed):
        """Create a random geometric graph using the supplied generator."""
        ...

    def add_grain(self, node: int) -> None:
        """Add one grain to the node and update grains_added."""
        ...

    def relax(self, relaxer: Relaxer) -> tuple[int, int]:
        """Relax the pile, update the counters, and return topplings and lost grains """
        ...

    @property
    def size(self):
        """ Number of nodes."""
        ...

    @property
    def grains_added(self):
        """ Grains added so far (counter)"""
        ...

    @property
    def grains_lost(self):
        """ Grains lost to the sink so far (counter) """
        ...

    @property
    def topplings(self):
        """ Topplings so far """
        ...

    @property
    def is_stable(self):
        """ Checks whether node is unstable """
        ...

    @property
    def centre_node(self):
        """Number of the node closest to the middle of the smallest rectangle containing all positions."""
        ...

    @property
    def heights(self):
        """ List with the height of each node """
        ...

    @property
    def positions(self):
        """ List with the position of each node """
        ...

    @property
    def thresholds(self):
        """ List with the threshold of each node."""
        ...

    @property
    def neighbours(self):
        """ List with the neighbours of each node """
        ...