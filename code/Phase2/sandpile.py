
from node import Node
from relaxers import Relaxer
from sandpile_support.graphs import random_geometric_graph

class Sandpile:

    def __init__(self, positions: list[tuple[float, float]], neighbours: list[tuple[int, ...]], sink_edges: list[int]):
        self._positions = positions
        self._neighbours = neighbours
        self._sink_edges = sink_edges
        self._grains_added = 0
        self._topplings = 0
        self._grains_lost = 0
        self._validate()
        self._nodes = self._create_nodes()


    def _validate(self):
        """ Check whether the three lists are of equal length """
        if not (len(self._positions) == len(self._neighbours) == len(self._sink_edges)):
            raise ValueError("The three list must have same length")

    def _create_nodes(self):
        """ Create one Node for each position."""
        nodes: list[Node] = []
        for p, n, s in zip(self._positions, self._neighbours, self._sink_edges):
            nodes.append(Node(p, n, s))
        return nodes


    @classmethod
    def square_grid(cls, rows: int, columns: int):
        """ Create a sandpile on a rectangular grid with the given number of rows and columns.
        Nodes are numbered row by row, so the node at row r, column c has index
        r * columns + c
        """

        # check whether rows and columns are positive
        if not isinstance(rows, int) or not isinstance(columns, int) or rows <= 0 or columns <= 0:
            raise ValueError("Rows and columns must be positive integers")

        positions, neighbours, sink_edges = [], [], []

        # stores the positions of each node
        for r in range(rows):
            for c in range(columns):
                positions.append((c, r)) 

        # check neighbours of each node, if there is no neighbour, a sink edge is incremented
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

        return cls(positions, neighbours, sink_edges)

    @classmethod
    def random_graph(cls, size: int, mean_degree: float, seed: int):
        """Create a random geometric graph using the supplied generator."""

        positions, neighbours, sink_edges = random_geometric_graph(size, mean_degree, seed)
        return cls(positions, neighbours, sink_edges)


    def add_grain(self, node: int) -> None:
        """Add one grain to the node and update grains_added."""
        
        self._nodes[node].add_grain()
        self._grains_added += 1

    def relax(self, relaxer: Relaxer) -> tuple[int, int]:
        """Relax the pile, update the counters, and return topplings and lost grains """
        
        number_of_topplings, number_of_lost_grains = relaxer.relax(self._nodes)

        self._topplings += number_of_topplings
        self._grains_lost += number_of_lost_grains

        return number_of_topplings, number_of_lost_grains
        

    @property
    def size(self) -> int:
        """ The number of nodes."""
        return len(self._nodes)

    @property
    def grains_added(self) -> int:
        """ Grains added so far (counter)"""
        return self._grains_added

    @property
    def grains_lost(self) -> int:
        """ Grains lost to the sink so far (counter) """
        return self._grains_lost

    @property
    def topplings(self) -> int:
        """ Topplings so far """
        return self._topplings

    @property
    def is_stable(self) -> bool:
        """ Returns True if no node is unstable """
        for node in self._nodes:
            if node.is_unstable:
                return False
        return True

    @property
    def centre_node(self) -> int:
        """Number of the node closest to the middle of the smallest rectangle containing all positions."""
        if self.size == 0:
            raise ValueError("An empty pile has no centre node.")

        xs = []
        ys = []

        for node in self._nodes:
            xs.append(node.position[0])
            ys.append(node.position[1])

        centre_x = (max(xs) + min(xs)) / 2
        centre_y = (max(ys) + min(ys)) / 2

        closest_node = 0
        closest_distance = float("inf")

        for i in range(self.size):
            x, y = self._nodes[i].position
            distance = ((x - centre_x) ** 2 + (y - centre_y) ** 2)

            if distance < closest_distance:
                closest_distance = distance
                closest_node = i

        return closest_node

    
    @property
    def heights(self) -> list[int]:
        """ List with the height of each node """
        return [node.height for node in self._nodes]

    @property
    def positions(self) -> list[tuple[float, float]]:
        """ List with the position of each node """
        return [node.position for node in self._nodes]

    @property
    def thresholds(self) -> list[int]:
        """ List with the threshold of each node."""
        return [node.threshold for node in self._nodes]

    @property
    def neighbours(self) -> list[list[int]]:
        """ List with the neighbours of each node """
        return [list(node.neighbours) for node in self._nodes]

    @property
    def nodes(self):
        """ The list of nodes in the pile """
        return self._nodes