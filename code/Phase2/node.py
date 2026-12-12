
"""Represent a single node in the Abelian sandpile model."""


class Node:
    """Represent a node with a position, neighbours, sink edges and height."""

    def __init__(
        self,
        position: tuple[float, float],
        neighbours: tuple[int, ...],
        sink_edges: int
    ) -> None:
        """Initialize a node with a height of zero.

        Args:
            position: The coordinates of the node.
            neighbours: The indices of neighbouring nodes.
            sink_edges: The number of edges leading to the sink.

        Returns:
            None.

        Raises:
            ValueError: If sink_edges is negative or
                the node has no edges.
        """
        self._check_edges(neighbours, sink_edges)
        self.position = position
        self.neighbours = tuple(neighbours)
        self.sink_edges = sink_edges
        self._height = 0

    @staticmethod
    def _check_edges(
        neighbours: tuple[int, ...],
        sink_edges: int
    ) -> None:
        """Validate the edges of a node.

        Args:
            neighbours: The indices of neighbouring nodes.
            sink_edges: The number of edges leading to the sink.

        Returns:
            None.

        Raises:
            ValueError: If sink_edges is negative or
                the node has no edges.
        """
        if sink_edges < 0:
            raise ValueError("Sink edges cannot be negative.")

        if len(neighbours) + sink_edges == 0:
            raise ValueError("A node must have at least one edge.")

    @property
    def height(self) -> int:
        """Return the current number of grains in the node."""
        return self._height

    @property
    def threshold(self) -> int:
        """Return the total number of neighbours and sink edges."""
        return len(self.neighbours) + self.sink_edges

    @property
    def is_unstable(self) -> bool:
        """Return True if the height is at least the threshold."""
        return self.height >= self.threshold

    def topple(self) -> int:
        """Remove grains from an unstable node.

        The node is assumed to be unstable.
        The relaxer distributes grains to the neighbours.

        Returns:
            The number of grains lost through sink edges.
        """
        self._height -= self.threshold
        return self.sink_edges

    def add_grain(self) -> None:
        """Add one grain to the node.

        Returns:
            None.
        """
        self._height += 1
