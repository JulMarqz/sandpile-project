# The supplied package `sandpile_support`

This package is part of Phase 2 of the sandpile project. Do not modify it,
and hand it in unchanged in your `code` folder. It has two modules:

* `sandpile_support.graphs` builds random geometric graphs with the function
  `random_geometric_graph`.
* `sandpile_support.view` draws a pile in a window with the class
  `SandpileView`, and redraws it every time you call its method `update`.

```text
from sandpile_support.graphs import random_geometric_graph
from sandpile_support.view import SandpileView
```

The docstrings of the two modules explain every detail. Read them with
`help(random_geometric_graph)` and `help(SandpileView)`, or open the files.

## The data format

The package works only with plain lists, never with your objects. A pile of
`n` nodes is described by lists of length `n`, and node `v` is described at
index `v` of every list:

| list | what `list[v]` is |
|---|---|
| `positions` | the point `(x, y)` where node `v` is drawn; `y` grows downwards |
| `neighbours` | the list of the numbers of the neighbours of `v` |
| `sink_edges` | the number of edges from `v` to the sink |
| `thresholds` | `len(neighbours[v]) + sink_edges[v]` |
| `heights` | the number of grains on node `v` |

For example, this grid with 2 rows and 3 columns, where node `r * 3 + c` is in
row `r` and column `c` and is drawn at `(c, r)`:

```text
    column 0   1   2
row 0      0 - 1 - 2
           |   |   |
row 1      3 - 4 - 5
```

is described by these lists:

```text
positions  = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)]
neighbours = [[1, 3], [0, 2, 4], [1, 5], [0, 4], [1, 3, 5], [2, 4]]
sink_edges = [2, 1, 2, 2, 1, 2]
thresholds = [4, 4, 4, 4, 4, 4]
```

Node 0 has 2 neighbours (1 and 3) and 2 sink edges; node 4 has 3 neighbours
and 1 sink edge. Every threshold is 4, as in Phase 1.

## Drawing a pile

This program draws the grid above and adds one grain at a time, to nodes 1,
2, 3, 4, 5, 0, 1, 2, and so on. After each grain, `update` redraws the pile
and waits 0.3 seconds, so you see a short movie. It does not topple
anything: at the end nodes 1 and 2 hold 4 grains and turn purple, because
they are unstable.

```python
from sandpile_support.view import SandpileView

positions = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)]
neighbours = [[1, 3], [0, 2, 4], [1, 5], [0, 4], [1, 3, 5], [2, 4]]
sink_edges = [2, 1, 2, 2, 1, 2]
thresholds = [len(neighbours[v]) + sink_edges[v] for v in range(6)]

view = SandpileView(positions, thresholds, neighbours)
heights = [0, 0, 0, 0, 0, 0]
for grains in range(1, 21):
    heights[grains % 6] += 1
    view.update(heights, grains, 0, 0, pause=0.3)
view.close()
```

In the window, every node is a dot coloured by how full it is, from very
light (empty) to dark red (full: one grain below its threshold); purple
means unstable. Nodes with a sink edge have a blue outline, edges are grey
lines, and the title shows the three counters you pass to `update`.

## A random geometric graph

`random_geometric_graph(size, mean_degree, seed)` returns the three lists
`positions`, `neighbours` and `sink_edges` of a graph with `size` nodes and
about `mean_degree` neighbours per node. The graph is connected and every
node can reach the sink; the same seed always gives the same graph.

```python
from sandpile_support.graphs import random_geometric_graph
from sandpile_support.view import SandpileView

positions, neighbours, sink_edges = random_geometric_graph(500, 6, 1)
thresholds = [len(neighbours[v]) + sink_edges[v] for v in range(500)]

view = SandpileView(positions, thresholds, neighbours)
view.update([0] * 500, 0, 0, 0, pause=3)
view.close()
```
