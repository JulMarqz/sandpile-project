"""A window that draws a sandpile on any graph and redraws it as it changes.

How to use it
    Create one view for each pile. Give it the new heights and counters with
    ``update`` as often as you like, and close it at the end. This example
    runs as it is: it draws a path of three nodes and fills it with grains::

        from sandpile_support.view import SandpileView

        # Three nodes in a row; the two end nodes have one sink edge each.
        positions = [(0, 0), (1, 0), (2, 0)]
        neighbours = [[1], [0, 2], [1]]
        thresholds = [2, 2, 2]

        view = SandpileView(positions, thresholds, neighbours)
        for grains in range(3):
            heights = [grains, grains, grains]
            view.update(heights, 3 * grains, 0, 0, pause=0.5)
        view.close()

The data
    The constructor receives the parts of the pile that never change, and
    ``update`` the parts that do. All are plain lists in node order: node
    ``v`` is described at index ``v`` of every list.

    * ``positions[v]`` is the point ``(x, y)`` where node ``v`` is drawn. On
      the screen ``y`` grows downwards, so row 0 of a grid is at the top.
    * ``thresholds[v]`` is the threshold of node ``v``: at least 1.
    * ``neighbours[v]`` is the list of the numbers of the neighbours of ``v``.
    * ``heights[v]`` is the number of grains on node ``v``. Heights at or
      above the threshold (unstable nodes) are drawn too.

    The view never changes the lists it receives.

What the picture shows
    * Every node is a dot coloured by how full it is: very light when it is
      empty, then yellow and orange, and dark red when it is full, that is,
      one grain below its threshold. The colour bar on the right explains
      the colours.
    * Purple dots are unstable nodes: their height is at least their
      threshold.
    * Nodes with at least one sink edge (their threshold is larger than
      their number of neighbours) have a blue outline; the others have a thin
      grey outline.
    * Every edge is a grey line.
    * The title shows the grains added, the grains lost and the topplings.

Animation
    ``update`` redraws the pile and then waits ``pause`` seconds (0.05 by
    default) while keeping the window responsive. Calling ``update`` in a loop
    therefore shows the pile changing, like a movie. A larger ``pause``
    slows the movie down; ``pause=0`` draws without waiting.

Limits
    On the computer used to test it, a pile of 10 000 nodes takes about half a
    second to open and 0.1 to 0.3 seconds per ``update``. While your program
    waits for input in the terminal, the window may not react: it is redrawn
    at the next ``update``. If the window is closed with the mouse,
    ``update`` does nothing, so your program can go on.
"""

import math

import matplotlib.pyplot as plt
from matplotlib.collections import EllipseCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize

# --- Colours: the same as in the figures of the project text ----------------

# Colours of the dots from empty (fullness 0) to full (fullness 1).
_FULLNESS_COLOURS = ["#fbf7ee", "#f6d58e", "#e8913f", "#a63d14"]
_UNSTABLE_COLOUR = "#5b2a86"  # purple, for fullness above 1
_SINK_OUTLINE_COLOUR = "#2f5f9e"  # blue outline of nodes with sink edges
_OUTLINE_COLOUR = "#8a8a8a"  # grey outline of the other nodes
# Dark enough that the edges of a large random graph are still visible.
_EDGE_COLOUR = "#8f8f8f"

# Fullness of an unstable node with threshold 1. Such a node is full when it
# is empty, so the formula of _fullness does not apply; any value above 1 is
# drawn in the unstable colour.
_UNSTABLE_FULLNESS = 2.0

# --- Sizes ------------------------------------------------------------------

# Spacing used when the pile has no edges, so that there is still a size.
_SPACING_WITHOUT_EDGES = 1.0
# A dot is at most 0.85 times the side of the square that each node has on
# average: on a grid this leaves a small gap between neighbouring dots.
_DOT_AREA_FACTOR = 0.85
# A dot is at most 1.3 times the spacing. Without this limit, dots on a small
# random graph, where nodes crowd together, would overlap heavily.
_DOT_SPACING_FACTOR = 1.3
# Width, in pixels, of the drawing area assumed when estimating dot sizes.
# It is about the width of the pile in a 7-inch window at 100 dots per inch.
_DRAWING_PIXELS = 480
# Dots at least 25 pixels wide get lines of full width; smaller dots get
# thinner lines, so that lines and outlines do not hide them.
_FULL_LINE_DOT_PIXELS = 25
# Width of the edges in points: 0.9 for large dots, and never below 0.35,
# because thinner grey lines are invisible and a connected random graph then
# looks like scattered dots.
_EDGE_WIDTH = 0.9
_MIN_EDGE_WIDTH = 0.35
# Width of the outlines in points, for large dots; sink outlines are three
# times thicker so that their blue is easy to see.
_OUTLINE_WIDTH = 0.4
_SINK_OUTLINE_WIDTH = 1.2
# An edge between opposite sides of the pile that is more than 3 times
# longer than the typical edge would cross the whole picture.
_ACROSS_LENGTH_FACTOR = 3
# Such edges are left out only when there are at least 3 of them. A random
# graph has at most 2, and they are real edges that join its groups.
_MIN_EDGES_ACROSS = 3

# --- Window -----------------------------------------------------------------

_WINDOW_TITLE = "Sandpile"
_FIGURE_SIZE = (7, 6.4)  # inches: room for a square pile and the colour bar
_COLOUR_BAR_SHRINK = 0.75  # the colour bar is 3/4 of the height of the pile
_COLOUR_BAR_GAP = 0.02  # gap between pile and colour bar, as a fraction
_COLOUR_BAR_TICKS = [0.0, 0.5, 1.0]
_COLOUR_BAR_LABELS = ["empty", "half full", "full"]
_COLOUR_BAR_TITLE = "how full the node is (purple: unstable)"
# Drawing order: things with a larger number are drawn on top.
_EDGE_LAYER = 1
_NODE_LAYER = 2


class SandpileView:
    """A window that shows one sandpile and redraws it on every update.

    See the module docstring for an example and for what the picture shows.
    """

    def __init__(
        self,
        positions: list[tuple[float, float]],
        thresholds: list[int],
        neighbours: list[list[int]],
    ) -> None:
        """Open a window and draw the pile with no grains.

        Args:
            positions: the point ``(x, y)`` where each node is drawn.
            thresholds: the threshold of each node; at least 1.
            neighbours: the list of the neighbours of each node.

        Raises:
            ValueError: if the lists are empty or do not have the same length.
        """
        _check_pile(positions, thresholds, neighbours)
        self._size = len(positions)
        self._thresholds = list(thresholds)
        spacing = _spacing(positions, neighbours)
        diameter = _dot_diameter(positions, spacing)
        line_scale = _line_scale(positions, spacing, diameter)
        is_sink = _sink_nodes(thresholds, neighbours)

        plt.ion()  # interactive mode: windows appear without stopping the program
        # A new window (figure) with one drawing area (axes) in it.
        self._figure, self._axes = plt.subplots(figsize=_FIGURE_SIZE)
        self._figure.canvas.manager.set_window_title(_WINDOW_TITLE)
        # add_collection puts a group of shapes into the drawing area.
        self._axes.add_collection(_edge_lines(positions, neighbours, line_scale))
        self._nodes = _node_dots(self._axes, positions, is_sink, diameter, line_scale)
        self._axes.add_collection(self._nodes)
        self._set_up_axes(positions, spacing)
        self._add_colour_bar()
        # set_title returns the text object, kept so that update can change it.
        self._title = self._axes.set_title("")
        plt.show(block=False)  # show the window and go on at once
        self.update([0] * self._size, 0, 0, 0)

    def update(
        self,
        heights: list[int],
        grains_added: int,
        grains_lost: int,
        topplings: int,
        pause: float = 0.05,
    ) -> None:
        """Redraw the pile with new heights and counters, then wait.

        Only the colours of the dots and the title change; the rest of the
        drawing is kept, so redrawing is fast. While it waits, the window
        stays responsive. If the window has been closed, nothing is drawn and
        ``update`` returns at once.

        Args:
            heights: the number of grains on each node, in node order.
            grains_added: the number of grains added so far.
            grains_lost: the number of grains lost so far.
            topplings: the number of topplings so far.
            pause: the number of seconds to wait after drawing. The default,
                0.05, is just long enough for the window to show the change;
                0 or less means no wait.

        Raises:
            ValueError: if ``heights`` does not have one value per node.
        """
        if len(heights) != self._size:
            raise ValueError(
                f"expected one height per node ({self._size}), got {len(heights)}"
            )
        # fignum_exists is False once the window has been closed, by close()
        # or with the mouse: then there is nothing to draw on.
        if not plt.fignum_exists(self._figure.number):
            return
        fullness = []
        for v in range(self._size):
            fullness.append(_fullness(heights[v], self._thresholds[v]))
        self._nodes.set_array(fullness)  # the colour map turns these into colours
        self._title.set_text(_title_text(grains_added, grains_lost, topplings))
        self._figure.canvas.draw_idle()  # ask for the window to be redrawn
        if pause > 0:
            # Redraw, handle mouse and window events, and wait pause seconds.
            self._figure.canvas.start_event_loop(pause)
        else:
            # Redraw and handle events without waiting. start_event_loop(0)
            # cannot be used: it waits forever.
            self._figure.canvas.flush_events()

    def close(self) -> None:
        """Close the window of this view. Other windows stay open."""
        plt.close(self._figure)

    def _set_up_axes(
        self, positions: list[tuple[float, float]], spacing: float
    ) -> None:
        """Show the whole pile with a margin, with y pointing down and no ticks.

        Args:
            positions: the position of every node.
            spacing: the typical distance between neighbours; used as margin.
        """
        x_min, x_max, y_min, y_max = _bounds(positions)
        self._axes.set_xlim(x_min - spacing, x_max + spacing)
        # The larger y is given first, so y grows downwards.
        self._axes.set_ylim(y_max + spacing, y_min - spacing)
        self._axes.set_aspect("equal")  # one unit is as long across as down
        self._axes.set_xticks([])  # no numbers along the axes
        self._axes.set_yticks([])

    def _add_colour_bar(self) -> None:
        """Add the colour bar that explains the colours, right of the pile."""
        # extend="max" adds an arrow at the top in the colour of unstable nodes.
        # panchor=False keeps a narrow pile centred in its space: otherwise it
        # moves next to the colour bar and its title runs off the window.
        bar = self._figure.colorbar(
            self._nodes,
            ax=self._axes,
            shrink=_COLOUR_BAR_SHRINK,
            pad=_COLOUR_BAR_GAP,
            extend="max",
            panchor=False,
        )
        bar.set_ticks(_COLOUR_BAR_TICKS)
        bar.set_ticklabels(_COLOUR_BAR_LABELS)
        bar.set_label(_COLOUR_BAR_TITLE)


# --- Drawing helpers: the only functions outside the class that use Matplotlib


def _edge_lines(
    positions: list[tuple[float, float]], neighbours: list[list[int]], line_scale: float
) -> LineCollection:
    """Return the edges of the pile as grey lines, ready to be drawn.

    Args:
        positions: the position of every node.
        neighbours: the neighbours of every node.
        line_scale: the factor from ``_line_scale`` for the line width.

    Returns:
        One collection with a line for every edge to draw.
    """
    segments = []
    for v, w in _edges_to_draw(positions, neighbours):
        segments.append((positions[v], positions[w]))
    width = max(_MIN_EDGE_WIDTH, _EDGE_WIDTH * line_scale)
    # A LineCollection draws many lines at once, much faster than one plot
    # call per edge. Its layer puts the lines underneath the dots.
    return LineCollection(
        segments, colors=_EDGE_COLOUR, linewidths=width, zorder=_EDGE_LAYER
    )


def _node_dots(
    axes: plt.Axes,
    positions: list[tuple[float, float]],
    is_sink: list[bool],
    diameter: float,
    line_scale: float,
) -> EllipseCollection:
    """Return the nodes of the pile as circles, ready to be coloured and drawn.

    Args:
        axes: the drawing area the circles will be added to.
        positions: the centre of every circle.
        is_sink: for every node, True if it has a sink edge.
        diameter: the diameter of the circles, in the units of the positions.
        line_scale: the factor from ``_line_scale`` for the outline width.

    Returns:
        One collection with a circle for every node.
    """
    count = len(positions)
    outline_colours = [_outline_colour(sink) for sink in is_sink]
    outline_widths = [_outline_width(sink, line_scale) for sink in is_sink]
    # Fullness 0 to 1 runs through the four colours; above 1 is "over".
    colour_map = LinearSegmentedColormap.from_list("fullness", _FULLNESS_COLOURS)
    colour_map = colour_map.with_extremes(over=_UNSTABLE_COLOUR)
    # An EllipseCollection draws many ellipses at once. With units="xy",
    # their widths and heights are in the units of the positions, like the
    # rest of the picture, so the dots grow and shrink with the window.
    # offset_transform says that the centres (offsets) are positions too.
    return EllipseCollection(
        [diameter] * count,  # widths
        [diameter] * count,  # heights: the same, so the ellipses are circles
        [0] * count,  # angles
        units="xy",
        offsets=positions,
        offset_transform=axes.transData,
        cmap=colour_map,
        norm=Normalize(vmin=0, vmax=1),
        edgecolors=outline_colours,
        linewidths=outline_widths,
        zorder=_NODE_LAYER,
    )


# --- Pure helpers: no Matplotlib, each can be tested on its own -------------


def _check_pile(
    positions: list[tuple[float, float]],
    thresholds: list[int],
    neighbours: list[list[int]],
) -> None:
    """Check that the pile has nodes and that the three lists match.

    Args:
        positions: the position of every node.
        thresholds: the threshold of every node.
        neighbours: the neighbours of every node.

    Raises:
        ValueError: if ``positions`` is empty or the lengths differ.
    """
    if len(positions) == 0:
        raise ValueError("expected at least one node, got an empty positions list")
    if len(thresholds) != len(positions) or len(neighbours) != len(positions):
        raise ValueError(
            "expected positions, thresholds and neighbours of the same length, "
            f"got {len(positions)}, {len(thresholds)} and {len(neighbours)}"
        )


def _fullness(height: int, threshold: int) -> float:
    """Return how full a node is: 0 when empty, 1 when full, above 1 when unstable.

    A node is full when it has one grain less than its threshold, so its
    fullness is ``height / (threshold - 1)``. A node with threshold 1 is
    already full when it is empty: its fullness is 0 when it is empty, and it
    is unstable otherwise.

    Args:
        height: the number of grains on the node.
        threshold: the threshold of the node; at least 1.

    Returns:
        The fullness of the node.

    Examples:
        >>> _fullness(0, 4)
        0.0
        >>> _fullness(2, 5)
        0.5
        >>> _fullness(3, 4)
        1.0
        >>> _fullness(4, 4) > 1
        True
    """
    if threshold == 1:
        if height == 0:
            return 0.0
        return _UNSTABLE_FULLNESS
    return height / (threshold - 1)


def _title_text(grains_added: int, grains_lost: int, topplings: int) -> str:
    """Return the title shown above the pile.

    Args:
        grains_added: the number of grains added so far.
        grains_lost: the number of grains lost so far.
        topplings: the number of topplings so far.

    Returns:
        The three counters with their names.
    """
    return (
        f"grains added: {grains_added}    grains lost: {grains_lost}"
        f"    topplings: {topplings}"
    )


def _sink_nodes(thresholds: list[int], neighbours: list[list[int]]) -> list[bool]:
    """Return, for every node, whether it has at least one sink edge.

    The threshold is the number of neighbours plus the number of sink edges,
    so a node has a sink edge exactly when its threshold is larger than its
    number of neighbours.

    Args:
        thresholds: the threshold of every node.
        neighbours: the neighbours of every node.

    Returns:
        True for every node with a sink edge, False for the others.
    """
    return [thresholds[v] > len(neighbours[v]) for v in range(len(thresholds))]


def _bounds(positions: list[tuple[float, float]]) -> tuple[float, float, float, float]:
    """Return the smallest and largest x and y of the positions.

    Args:
        positions: the position of every node; at least one.

    Returns:
        ``(x_min, x_max, y_min, y_max)``.
    """
    xs = [x for x, _ in positions]
    ys = [y for _, y in positions]
    return min(xs), max(xs), min(ys), max(ys)


def _median(values: list[float]) -> float:
    """Return the median: the middle value, or the mean of the two middle ones.

    Args:
        values: at least one number.

    Returns:
        The median of ``values``.
    """
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def _spacing(
    positions: list[tuple[float, float]], neighbours: list[list[int]]
) -> float:
    """Return the typical distance between a node and its closest neighbour.

    It is the median, over all nodes with neighbours, of the distance to the
    closest neighbour: 1 for the grids of the project. Edges of length 0 (two
    nodes drawn at the same place) are ignored.

    Args:
        positions: the position of every node.
        neighbours: the neighbours of every node.

    Returns:
        The spacing, or 1.0 if the pile has no edge longer than 0.
    """
    closest = []
    for v in range(len(positions)):
        lengths = [math.dist(positions[v], positions[w]) for w in neighbours[v]]
        positive = [length for length in lengths if length > 0]
        if positive:
            closest.append(min(positive))
    if not closest:
        return _SPACING_WITHOUT_EDGES
    return _median(closest)


def _dot_diameter(positions: list[tuple[float, float]], spacing: float) -> float:
    """Return the diameter of the dots, in the units of the positions.

    Two rules limit the size, and the smaller result is used:

    * the area rule: the pile plus a margin of half a spacing on every side
      is shared equally by the nodes, and a dot takes 0.85 times the side of
      its share. On a grid each node has a square of side ``spacing``.
    * the spacing rule: a dot is at most 1.3 times the spacing.

    The area rule alone gives large, heavily overlapping dots on small random
    graphs; the spacing rule alone gives tiny dots on large random graphs.

    Args:
        positions: the position of every node.
        spacing: the value of ``_spacing`` for the pile.

    Returns:
        The diameter of every dot.
    """
    x_min, x_max, y_min, y_max = _bounds(positions)
    area = (x_max - x_min + spacing) * (y_max - y_min + spacing)
    area_per_node = area / len(positions)
    by_area = _DOT_AREA_FACTOR * math.sqrt(area_per_node)
    by_spacing = _DOT_SPACING_FACTOR * spacing
    return min(by_area, by_spacing)


def _line_scale(
    positions: list[tuple[float, float]], spacing: float, diameter: float
) -> float:
    """Return a factor between 0 and 1 for the width of lines and outlines.

    Lines of full width would hide small dots, so lines are thinner when the
    dots are smaller than 25 pixels. The size of a dot in pixels is estimated
    for a drawing area 480 pixels wide that shows the pile with a margin of
    one spacing on every side.

    Args:
        positions: the position of every node.
        spacing: the value of ``_spacing`` for the pile.
        diameter: the value of ``_dot_diameter`` for the pile.

    Returns:
        1 for dots of 25 pixels or more, less for smaller dots.
    """
    x_min, x_max, y_min, y_max = _bounds(positions)
    shown = max(x_max - x_min, y_max - y_min) + 2 * spacing
    dot_pixels = _DRAWING_PIXELS * diameter / shown
    return min(1.0, dot_pixels / _FULL_LINE_DOT_PIXELS)


def _outline_colour(is_sink: bool) -> str:
    """Return the colour of the outline of a dot.

    Args:
        is_sink: True if the node has a sink edge.

    Returns:
        Blue for nodes with a sink edge, grey for the others.
    """
    if is_sink:
        return _SINK_OUTLINE_COLOUR
    return _OUTLINE_COLOUR


def _outline_width(is_sink: bool, line_scale: float) -> float:
    """Return the width of the outline of a dot, in points.

    Args:
        is_sink: True if the node has a sink edge.
        line_scale: the value of ``_line_scale`` for the pile.

    Returns:
        The width: thicker for nodes with a sink edge.
    """
    if is_sink:
        return _SINK_OUTLINE_WIDTH * line_scale
    return _OUTLINE_WIDTH * line_scale


def _edges_to_draw(
    positions: list[tuple[float, float]], neighbours: list[list[int]]
) -> list[tuple[int, int]]:
    """Return the edges to draw: all of them, except edges across the pile.

    An edge across the pile joins nodes on opposite sides of the pile (the
    smallest and largest x, or the smallest and largest y) and is more than 3
    times longer than the median edge. Drawn, such edges would cross the
    whole picture, so they are left out when the pile has at least 3 of
    them. Every other edge is drawn.

    A random geometric graph has at most 2 edges across the pile: its
    leftmost node can be joined to its rightmost node, and its top node to
    its bottom node. These are real edges that join its groups, so every
    edge of a random graph is drawn and students can see it is connected.

    Args:
        positions: the position of every node.
        neighbours: the neighbours of every node.

    Returns:
        Every edge to draw once, as a pair ``(v, w)`` with ``v < w``.
    """
    edges = _all_edges(neighbours)
    if not edges:
        return []
    typical = _median([math.dist(positions[v], positions[w]) for v, w in edges])
    bounds = _bounds(positions)
    across = []
    others = []
    for edge in edges:
        if _is_across(edge, positions, bounds, typical):
            across.append(edge)
        else:
            others.append(edge)
    if len(across) < _MIN_EDGES_ACROSS:
        return edges
    return others


def _all_edges(neighbours: list[list[int]]) -> list[tuple[int, int]]:
    """Return every edge once.

    Args:
        neighbours: the neighbours of every node.

    Returns:
        The edges as pairs ``(v, w)`` with ``v < w``.
    """
    edges = []
    for v in range(len(neighbours)):
        for w in neighbours[v]:
            if v < w:
                edges.append((v, w))
    return edges


def _is_across(
    edge: tuple[int, int],
    positions: list[tuple[float, float]],
    bounds: tuple[float, float, float, float],
    typical: float,
) -> bool:
    """Return True if ``edge`` joins opposite sides and is much too long.

    Args:
        edge: the two nodes ``(v, w)`` of the edge.
        positions: the position of every node.
        bounds: the value of ``_bounds`` for the pile.
        typical: the median length of the edges.

    Returns:
        True if the edge joins opposite sides of the pile and is more than 3
        times longer than ``typical``.
    """
    x_min, x_max, y_min, y_max = bounds
    v, w = edge
    x1, y1 = positions[v]
    x2, y2 = positions[w]
    opposite = _spans(x1, x2, x_min, x_max) or _spans(y1, y2, y_min, y_max)
    length = math.dist(positions[v], positions[w])
    return opposite and length > _ACROSS_LENGTH_FACTOR * typical


def _spans(a: float, b: float, low: float, high: float) -> bool:
    """Return True if the coordinates ``a`` and ``b`` are ``low`` and ``high``.

    Args:
        a: a coordinate of one end of an edge.
        b: the same coordinate of the other end.
        low: the smallest value of this coordinate in the pile.
        high: the largest value of this coordinate in the pile.

    Returns:
        True if one end is at ``low``, the other at ``high``, and they differ.
    """
    return low < high and min(a, b) == low and max(a, b) == high
