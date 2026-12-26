"""Draw the class diagram for the report (black and white)."""

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

LINE = 0.3  # height of one line of text


def class_box(ax: plt.Axes, x: float, top: float, width: float, name: str,
              data: list[str], methods: list[str],
              italic: bool = False) -> None:
    """Draw a class with its upper left corner at (x, top)."""
    y = top
    for part in ([name], data, methods):
        if not part:
            continue
        height = len(part) * LINE + 0.16
        ax.add_patch(Rectangle((x, y - height), width, height,
                               facecolor="white", edgecolor="black"))
        for i, text in enumerate(part):
            title = part[0] == name
            ax.text(x + width / 2 if title else x + 0.1,
                    y - 0.08 - (i + 0.5) * LINE, text,
                    ha="center" if title else "left", va="center",
                    fontsize=8 if title else 7,
                    fontweight="bold" if title else "normal",
                    style="italic" if italic else "normal")
        y -= height


def line(ax: plt.Axes, xs: list[float], ys: list[float],
         style: str = "-") -> None:
    """Draw a black line through the given points."""
    ax.plot(xs, ys, color="black", linestyle=style, linewidth=1)


def main() -> None:
    """Draw the diagram and save it as a PDF."""
    fig, ax = plt.subplots(figsize=(6.3, 4.6))

    class_box(ax, 0.1, 7.0, 3.6, "Sandpile",
              ["- _nodes: list[Node]", "- _grains_added: int",
               "- _grains_lost: int", "- _topplings: int"],
              ["+ square_grid(rows, columns)",
               "+ random_graph(size, mean_degree, seed)",
               "+ add_grain(node)", "+ relax(relaxer)",
               "+ size, is_stable, centre_node"])
    class_box(ax, 5.7, 7.0, 3.2, "Node",
              ["+ position: tuple[float, float]",
               "+ neighbours: tuple[int, ...]",
               "+ sink_edges: int", "- _height: int"],
              ["+ height, threshold, is_unstable",
               "+ add_grain()", "+ topple(): int"])
    class_box(ax, 3.2, 2.9, 2.6, "Relaxer (abstract)", [],
              ["+ name", "+ relax(nodes)"], italic=True)
    class_box(ax, 1.3, 1.0, 2.4, "ScanRelaxer", [],
              ["+ name", "+ relax(nodes)"])
    class_box(ax, 5.3, 1.0, 2.4, "StackRelaxer", [],
              ["+ name", "+ relax(nodes)"])

    # Sandpile contains nodes: filled diamond at the Sandpile end
    ax.add_patch(Polygon([(3.7, 6.2), (3.95, 6.32), (4.2, 6.2), (3.95, 6.08)],
                         color="black"))
    line(ax, [4.2, 5.7], [6.2, 6.2])
    ax.text(5.55, 6.3, "*", fontsize=11, ha="center")

    # Sandpile uses a relaxer: dashed arrow
    line(ax, [1.9, 1.9, 3.2], [3.6, 2.4, 2.4], "--")
    ax.annotate("", xy=(3.2, 2.4), xytext=(2.9, 2.4),
                arrowprops={"arrowstyle": "->", "color": "black"})
    ax.text(2.0, 2.65, "uses", fontsize=7)

    # inheritance: open triangle at the abstract class
    ax.add_patch(Polygon([(4.5, 1.68), (4.3, 1.42), (4.7, 1.42)],
                         facecolor="white", edgecolor="black"))
    line(ax, [4.5, 4.5], [1.42, 1.25])
    line(ax, [2.5, 2.5, 6.5, 6.5], [1.0, 1.25, 1.25, 1.0])

    ax.set_xlim(0, 9)
    ax.set_ylim(-0.35, 7.1)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig("class_diagram.pdf", bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()