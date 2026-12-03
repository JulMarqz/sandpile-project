"""Random geometric graphs for the sandpile project.

This module provides one function, ``random_geometric_graph``, which builds a
random graph on which a sandpile can live: random points in a square, joined
when they are close to each other, with sink edges near the border.

The data format
    A graph with ``n`` nodes is given by three lists of length ``n``. The
    nodes are numbered 0 to ``n - 1``, and node ``v`` is described at index
    ``v`` of every list:

    * ``positions[v]`` is the point ``(x, y)`` where node ``v`` is drawn;
    * ``neighbours[v]`` is the list of the numbers of the neighbours of ``v``;
    * ``sink_edges[v]`` is the number of edges from ``v`` to the sink.

    The threshold of node ``v`` is ``len(neighbours[v]) + sink_edges[v]``.
    These are exactly the three lists that the constructor of your
    ``Sandpile`` class receives.

Example
    >>> from sandpile_support.graphs import random_geometric_graph
    >>> positions, neighbours, sink_edges = random_geometric_graph(100, 6, 1)
    >>> len(positions), len(neighbours), len(sink_edges)
    (100, 100, 100)
    >>> random_geometric_graph(100, 6, 1) == (positions, neighbours, sink_edges)
    True

Guarantees and limits
    The graph is always connected, and at least one node has a sink edge, so
    every node can reach the sink and every relaxation ends. The same
    arguments always give the same graph. The docstring of
    ``random_geometric_graph`` lists every guarantee.

    On the computer used to test it, a graph of 10 000 nodes with
    ``mean_degree`` 6 takes about half a second to build, and 2 000 nodes
    take a few hundredths of a second. With a smaller ``mean_degree`` the
    points form many more separate groups, and joining them is slow for large
    graphs: 10 000 nodes take about 2 seconds with ``mean_degree`` 5, 20
    seconds with 4, and over half a minute with 3 or less.
"""

import math
import random

# A node closer to the border of the square than this fraction of the radius
# gets a sink edge. Half a radius gives a band about one node thick, like the
# border of a grid.
_SINK_BAND = 0.5


def random_geometric_graph(
    size: int, mean_degree: float, seed: int
) -> tuple[list[tuple[float, float]], list[list[int]], list[int]]:
    """Return a connected random geometric graph with ``size`` nodes.

    The nodes are random points in the unit square (``x`` and ``y`` between 0
    and 1), numbered in the order in which they are drawn: the numbering is
    therefore random with respect to position. Two nodes are neighbours when
    they are closer than a radius chosen so that a node has about
    ``mean_degree`` neighbours on average. Every node closer than half a
    radius to the border of the square gets one sink edge.

    Random points can form separate groups that no edge joins. A group
    without a sink edge could never lose its grains, so relaxing the pile
    could go on forever, and the picture would look broken. Therefore, while
    there is more than one group, the smallest group is joined to the rest by
    an edge between its two closest nodes, one inside the group and one
    outside it. These few extra edges are a little longer than the radius.

    Guarantees:
        * The three lists have length ``size``.
        * Every position lies in the unit square.
        * The neighbours are symmetric (``w`` is in ``neighbours[v]`` exactly
          when ``v`` is in ``neighbours[w]``), each list is sorted in
          increasing order, no node is its own neighbour, and there are no
          duplicates.
        * The graph is connected and at least one node has a sink edge, so
          every node can reach the sink.
        * Every threshold, ``len(neighbours[v]) + sink_edges[v]``, is at
          least 1.
        * The same arguments always give identical lists.
        * For large graphs the average number of neighbours is close to
          ``mean_degree``. Nodes near the border have fewer neighbours, so it
          is slightly lower: about 5.9 for 6 at 10 000 nodes.

    Args:
        size: the number of nodes; at least 1.
        mean_degree: the wanted average number of neighbours; positive.
        seed: the seed of the random numbers; the same seed gives the same
            graph.

    Returns:
        The three lists ``(positions, neighbours, sink_edges)``, in node order.

    Raises:
        ValueError: if ``size`` is less than 1 or ``mean_degree`` is not
            positive.
    """
    _check_arguments(size, mean_degree)
    # A generator of our own, so that the global random numbers are not used.
    rng = random.Random(seed)
    radius = _radius(size, mean_degree)
    positions = [(rng.random(), rng.random()) for _ in range(size)]
    neighbours = _close_pairs(positions, radius)
    _connect(positions, neighbours)
    for adjacent in neighbours:
        adjacent.sort()
    sink_edges = _sink_edges(positions, radius)
    return positions, neighbours, sink_edges


def _check_arguments(size: int, mean_degree: float) -> None:
    """Check the arguments of ``random_geometric_graph``.

    Args:
        size: the number of nodes.
        mean_degree: the wanted average number of neighbours.

    Raises:
        ValueError: if ``size`` is less than 1 or ``mean_degree`` is not
            positive.
    """
    if size < 1:
        raise ValueError(f"size must be at least 1, got {size}")
    if mean_degree <= 0:
        raise ValueError(f"mean_degree must be positive, got {mean_degree}")


def _radius(size: int, mean_degree: float) -> float:
    """Return the radius that gives each node about ``mean_degree`` neighbours.

    The other nodes of a node are spread over the unit square, whose area is
    1. On average, ``size * pi * radius ** 2`` of them lie in the circle of
    the given radius around it. Setting this equal to ``mean_degree`` gives
    the radius.

    Args:
        size: the number of nodes.
        mean_degree: the wanted average number of neighbours.

    Returns:
        The radius.
    """
    return math.sqrt(mean_degree / (math.pi * size))


def _close_pairs(
    positions: list[tuple[float, float]], radius: float
) -> list[list[int]]:
    """Return the neighbours of every node: the nodes closer than ``radius``.

    Comparing every pair of nodes is O(n²): it needs about ``n * n / 2``
    distances, 50 million for 10 000 nodes, which takes far too long.
    Instead, the square is cut into square buckets of side ``radius``. Two
    nodes closer than ``radius`` are always in the same bucket or in adjacent
    buckets, so each node is compared only with the few nodes in the 9
    buckets around it, and the work is about O(n).

    Args:
        positions: the position of every node.
        radius: the largest distance between neighbours (not included).

    Returns:
        The list of neighbours of every node, in no particular order.
    """
    buckets = _make_buckets(positions, radius)
    neighbours: list[list[int]] = [[] for _ in positions]
    for v in range(len(positions)):
        for w in _nodes_near(_bucket_of(positions[v], radius), buckets):
            if v < w and math.dist(positions[v], positions[w]) < radius:
                neighbours[v].append(w)
                neighbours[w].append(v)
    return neighbours


def _bucket_of(point: tuple[float, float], radius: float) -> tuple[int, int]:
    """Return the bucket that contains ``point``.

    Args:
        point: a point ``(x, y)`` with non-negative coordinates.
        radius: the side of the buckets.

    Returns:
        The bucket ``(column, row)``; bucket ``(0, 0)`` has a corner at the
        origin.
    """
    x, y = point
    return int(x / radius), int(y / radius)


def _make_buckets(
    positions: list[tuple[float, float]], radius: float
) -> dict[tuple[int, int], list[int]]:
    """Put every node into the bucket that contains its position.

    Args:
        positions: the position of every node.
        radius: the side of the buckets.

    Returns:
        A dictionary from each bucket that is not empty to its nodes.
    """
    buckets: dict[tuple[int, int], list[int]] = {}
    for v in range(len(positions)):
        bucket = _bucket_of(positions[v], radius)
        if bucket not in buckets:
            buckets[bucket] = []
        buckets[bucket].append(v)
    return buckets


def _nodes_near(
    bucket: tuple[int, int], buckets: dict[tuple[int, int], list[int]]
) -> list[int]:
    """Return the nodes in ``bucket`` and in the 8 buckets around it.

    Args:
        bucket: a bucket ``(column, row)``.
        buckets: the nodes of every bucket that is not empty.

    Returns:
        The numbers of the nodes in these 9 buckets.
    """
    column, row = bucket
    nodes = []
    for column_step in (-1, 0, 1):
        for row_step in (-1, 0, 1):
            nearby = (column + column_step, row + row_step)
            if nearby in buckets:
                nodes.extend(buckets[nearby])
    return nodes


def _connect(
    positions: list[tuple[float, float]], neighbours: list[list[int]]
) -> None:
    """Add edges until every node can reach every other node.

    While there is more than one group, the smallest group is joined by one
    new edge to the closest node outside it. All groups are found again after
    every new edge. This is the simplest correct way, and it is fast enough
    when there are few groups: about half a second for 10 000 nodes with a
    mean degree of 6, which leaves about 70 groups to join.

    Args:
        positions: the position of every node.
        neighbours: the neighbours of every node; new edges are added to it.
    """
    groups = _components(neighbours)
    while len(groups) > 1:
        v, w = _closest_pair(positions, _smallest_group(groups))
        neighbours[v].append(w)
        neighbours[w].append(v)
        groups = _components(neighbours)


def _components(neighbours: list[list[int]]) -> list[list[int]]:
    """Return the groups of nodes that are joined by paths of edges.

    Args:
        neighbours: the neighbours of every node.

    Returns:
        One list of nodes for each group. Groups are listed in the order of
        their smallest node, so the result is always the same.
    """
    seen = [False] * len(neighbours)
    groups = []
    for start in range(len(neighbours)):
        if not seen[start]:
            groups.append(_collect_group(start, neighbours, seen))
    return groups


def _collect_group(
    start: int, neighbours: list[list[int]], seen: list[bool]
) -> list[int]:
    """Return every node that can be reached from ``start``.

    The nodes still to visit are kept on a stack. Each node is marked in
    ``seen`` when it is first found, so that it is visited only once.

    Args:
        start: the node where the search starts; not yet seen.
        neighbours: the neighbours of every node.
        seen: ``seen[v]`` is True for every node already found; the nodes of
            the new group are marked in it.

    Returns:
        The nodes of the group of ``start``.
    """
    group = []
    stack = [start]
    seen[start] = True
    while stack:
        v = stack.pop()
        group.append(v)
        for w in neighbours[v]:
            if not seen[w]:
                seen[w] = True
                stack.append(w)
    return group


def _smallest_group(groups: list[list[int]]) -> list[int]:
    """Return the group with the fewest nodes (the first one if there is a tie).

    Args:
        groups: a list of at least one group.

    Returns:
        The smallest group.
    """
    smallest = groups[0]
    for group in groups:
        if len(group) < len(smallest):
            smallest = group
    return smallest


def _closest_pair(
    positions: list[tuple[float, float]], group: list[int]
) -> tuple[int, int]:
    """Return the closest pair of nodes with one node inside ``group``.

    Args:
        positions: the position of every node.
        group: some, but not all, of the nodes.

    Returns:
        The pair ``(v, w)`` where ``v`` is in ``group``, ``w`` is not, and
        their distance is as small as possible.
    """
    inside = set(group)
    outside = [w for w in range(len(positions)) if w not in inside]
    best_distance = math.inf
    best_pair = (group[0], outside[0])
    for v in group:
        for w in outside:
            distance = math.dist(positions[v], positions[w])
            if distance < best_distance:
                best_distance = distance
                best_pair = (v, w)
    return best_pair


def _sink_edges(positions: list[tuple[float, float]], radius: float) -> list[int]:
    """Return the number of sink edges of every node: 1 near the border, else 0.

    A node gets one sink edge when it is closer than half a radius to the
    border of the square. If no node is that close, which can happen in very
    small graphs, the node closest to the border gets one, so that grains can
    always leave the pile.

    Args:
        positions: the position of every node, inside the unit square.
        radius: the radius used to choose the neighbours.

    Returns:
        The number of sink edges of every node.
    """
    band = _SINK_BAND * radius
    sink_edges = []
    for point in positions:
        if _distance_to_border(point) < band:
            sink_edges.append(1)
        else:
            sink_edges.append(0)
    if sum(sink_edges) == 0:
        sink_edges[_closest_to_border(positions)] = 1
    return sink_edges


def _distance_to_border(point: tuple[float, float]) -> float:
    """Return the distance from ``point`` to the border of the unit square.

    Args:
        point: a point ``(x, y)`` inside the unit square.

    Returns:
        The distance to the nearest of the four sides.
    """
    x, y = point
    return min(x, y, 1 - x, 1 - y)


def _closest_to_border(positions: list[tuple[float, float]]) -> int:
    """Return the node closest to the border of the unit square.

    Args:
        positions: the position of every node; at least one.

    Returns:
        The number of the closest node (the smallest one if there is a tie).
    """
    closest = 0
    for v in range(1, len(positions)):
        if _distance_to_border(positions[v]) < _distance_to_border(positions[closest]):
            closest = v
    return closest
