
from node import Node
from relaxers import Relaxer
from sandpile_support.graphs import random_geometric_graph

class Sandpile:

    def __init__(self, positions: list[tuple[float, float]], neighbours: list[tuple[int, ...]], sink_edges: list[int]):
        
        if not (len(positions) == len(neighbours) == len(sink_edges)):
                   raise ValueError("The three list must have same length")
        
        self._positions = positions
        self._neighbours = neighbours
        self._sink_edges = sink_edges
        self._grains_added = 0

        self._nodes: list[Node] = []

        for p, n, s in zip(positions, neighbours, sink_edges):
            self._nodes.append(Node(p, n, s)) # may be changed

    @classmethod
    def square_grid(cls, rows: int, columns: int):
        """ Creates the grid """

        # check whether rows and columns are positive
        if rows <= 0 or columns <= 0:
            raise ValueError("Rows and columns must be positive")

        positions, neighbours, sink_edges = [], [], []

        # stores the positions of each node
        for r in range(rows):
            for c in range(columns):
                positions.append((r, c)) 


        # check neighbours of each node
        for c, r in positions:
            node_neighbours = [] # temporary for the current node    
            sink_edge = 0  # temporary for the current node

            # north
            if r > 0:
                node_neighbours.append((r - 1) * columns + c)
            else:
                sink_edge += 1

            # south
            if r < rows - 1:
                node_neighbours.append((r + 1) * columns + c)
            else:
                sink_edge += 1

            # west
            if c > 0:
                node_neighbours.append(r * columns + (c - 1))
            else:
                sink_edge += 1

            # east
            if c < columns - 1:
                node_neighbours.append(r * columns + (c + 1))
            else:
                sink_edge += 1

            neighbours.append(node_neighbours)
            sink_edges.append(sink_edge)

        return cls(positions, neighbours, sink_edge)
        

    @classmethod
    def random_graph(cls, size: int, mean_degree: float, seed: int):
        """Create a random geometric graph using the supplied generator."""

        positions, neighbours, sink_edges = random_geometric_graph(cls.size, cls.mean_degree, cls.seed)
        return cls(positions, neighbours, sink_edges)


    def add_grain(self, node: int) -> None:
        """Add one grain to the node and update grains_added."""
        
        self._nodes[node].add_grain()
        self._grains_added += 1

    def relax(self, relaxer: Relaxer) -> tuple[int, int]:
        """Relax the pile, update the counters, and return topplings and lost grains """
        ... # skal først laves senere, spring over for nu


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