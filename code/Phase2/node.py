

# may be a dataclass
class Node: 

    def __init__(self, position, neighbours, sink_edges, height):
        """Store position, neighbours (as a tuple) and sink_edges.
        Set the height to 0 by default."""

        self._check_edges(neighbours, sink_edges)  # helper method
        self.position = position
        self.neighbours = tuple(neighbours)
        self.sink_edges = sink_edges
        self._height = height


    @staticmethod
    def _check_edges(neighbours, sink_edges) -> None:
        """Raise ValueError if sink_edges is negative
        or if there are no edges at all."""
        ...

    def check_edges(self, sinkd_edges):
        """ raises a ValueError if the number of sink edges is negative 
        or if the node has no edges at all """
        ...

    @property 
    def height(self):
        ...

    @property
    def threshold(self):
        ...

    @property
    def is_unstable(self):
        ...

    def topple(self):
        ...

    def add_grain(self):
        ...