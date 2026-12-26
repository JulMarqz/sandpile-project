"""Draw the module diagram for the report (black and white)."""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle


def box(ax: plt.Axes, x: float, y: float, width: float, title: str,
        text: str, style: str = "-") -> None:
    """Draw a module box with its lower left corner at (x, y)."""
    ax.add_patch(Rectangle((x, y), width, 0.8, fill=True, facecolor="white",
                           edgecolor="black", linestyle=style))
    ax.text(x + width / 2, y + 0.52, title, ha="center", va="center",
            family="monospace", fontsize=7, fontweight="bold")
    ax.text(x + width / 2, y + 0.22, text, ha="center", va="center", fontsize=7)


def group(ax: plt.Axes, x: float, y: float, width: float, label: str) -> None:
    """Draw a grey background behind a layer of modules."""
    ax.add_patch(Rectangle((x, y), width, 1.2, facecolor="0.92", edgecolor="none"))
    ax.text(x, y + 1.3, label, style="italic", fontsize=7)


def arrow(ax: plt.Axes, start: tuple[float, float], end: tuple[float, float],
          style: str = "-", bend: float = 0.0) -> None:
    """Draw an arrow from start to end."""
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=9,
                                 linestyle=style, color="black", shrinkA=0,
                                 shrinkB=0, connectionstyle=f"arc3,rad={bend}"))


def main() -> None:
    """Draw the diagram and save it as PDF and PNG."""
    fig, ax = plt.subplots(figsize=(6.3, 3.4))

    group(ax, 0.2, 4.1, 6.3, "programs")
    box(ax, 0.4, 4.3, 2.4, "sandpile_cli.py", "user interaction")
    box(ax, 3.9, 4.3, 2.4, "experiment.py", "efficiency study")

    box(ax, 0.4, 2.65, 2.4, "sandpile_support.view", "supplied", "--")
    box(ax, 7.5, 4.3, 2.2, "test_*.py", "unit tests")
    


    group(ax, 0.2, 0.9, 10.1, "model (no input, output or drawing)")
    box(ax, 0.4, 1.1, 1.7, "node.py", "Node")
    box(ax, 2.7, 1.1, 2.0, "relaxers.py", "Relaxer classes")
    box(ax, 5.3, 1.1, 1.7, "sandpile.py", "Sandpile")
    box(ax, 7.5, 1.1, 2.6, "sandpile_support.graphs", "supplied", "--")

    arrow(ax, (1.6, 4.3), (1.6, 3.45))                  # cli -> view
    arrow(ax, (5.1, 4.1), (5.1, 2.1))                   # programs -> model
    ax.text(5.2, 3.0, "use the model", fontsize=7)
    arrow(ax, (7.5, 4.7), (6.5, 4.7), "--")             # tests -> programs
    arrow(ax, (8.6, 4.3), (8.6, 2.1), "--")             # tests -> model
    ax.text(8.7, 3.0, "test", fontsize=7)

    arrow(ax, (2.7, 1.5), (2.1, 1.5))                   # relaxers -> node
    arrow(ax, (5.3, 1.5), (4.7, 1.5))                   # sandpile -> relaxers
    arrow(ax, (7.0, 1.5), (7.5, 1.5))                   # sandpile -> graphs
    arrow(ax, (6.1, 1.1), (1.25, 1.1), bend=-0.14)      # sandpile -> node

    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig("module_diagram.pdf", bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()