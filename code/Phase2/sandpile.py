
from node import Node
from relaxers import Relaxer
from sandpile_support.graphs import random_geometric_graph

class Sandpile:

    def __init__(self, positions: list[tuple[float, float]], neighbours: list[tuple[int, ...]], sink_edges: list[int]):
        
        self._positions = positions
        self._neigbours = neighbours
        self._sink_edges = sink_edges

        #TypeError and ValueError check using private static method
        self._check_lists(positions, neighbours, sink_edges) 

        self._nodes = []

        for position, neigbours, sink_edges in zip(position, neighbours, sink_edges):
            self._nodes.append(position, neigbours, sink_edges)

        


    @staticmethod
    def _check_lists(neighbours, sink_edges, positions) -> None:
       """ Checks whether the lists have the correct type and are of the same length"""

       for i in (positions, neighbours, sink_edges):
           if not isinstance(i, list):
               raise TypeError("neighbours, sink_edges and positions must be lists")
           
       if not (len(positions) == len(neighbours) == len(sink_edges)):
           raise ValueError("The three list must have same length")


    @classmethod
    def square_grid(cls, rows, columns):
        """Create the grid: node r*C + c has position (c, r)"""
        ...

    @classmethod
    def random_graph(cls, size, mean_degree, seed):
        """Create a random geometric graph using the supplied generator."""

        # use random_geometric_graph
        ...
    



    def add_grain(self, node: int) -> None:
        """Add one grain to the node and update grains_added."""
        ...

    def relax(self, relaxer: Relaxer) -> tuple[int, int]:
        """Relax the pile, update the counters, and return topplings and lost grains """
        ...

    @property
    def size(self):
        """ The number of nodes."""
        return len(self._nodes)

    @property
    def grains_added(self):
        """ Grains added so far (counter)"""
        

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