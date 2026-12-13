
"""Represent a single node in the Abelian sandpile model."""


class Node:
    """A node with a position, neighbours, sink edges and grains."""

    def __init__(
        self,
        position: tuple[float, float],
        neighbours: tuple[int, ...],
        sink_edges: int
    ) -> None:
        """Create a new node with spatial coordinates position,
        connected to the nodes with indices in neighbours,
        with sink_edges edges leading to the sink and an
        initial height of zero.

        Raise ValueError if sink_edges is negative or if
        the node has no edges at all.
        """
        if sink_edges < 0:
            raise ValueError("The number of sink edges cannot be negative.")

        if len(neighbours) + sink_edges == 0:
            raise ValueError("A node must have at least one edge.")

        self.position = position
        self.neighbours = tuple(neighbours)
        self.sink_edges = sink_edges
        self._height = 0

    @property
    def height(self) -> int:
        """Return the number of grains in the node."""
        return self._height

    @property
    def threshold(self) -> int:
        """Return the total number of neighbour edges and sink edges."""
        return len(self.neighbours) + self.sink_edges

    @property
    def is_unstable(self) -> bool:
        """Return True if the height is at least the threshold."""
        return self.height >= self.threshold

    def add_grain(self) -> None:
        """Add one grain to the node without returning a value."""
        self._height += 1

    def topple(self) -> int:
        """Remove threshold grains and return the number lost to the sink.

        The node is assumed to be unstable. The relaxer distributes
        grains to the neighbours.
        """
        self._height -= self.threshold
        return self.sink_edges
