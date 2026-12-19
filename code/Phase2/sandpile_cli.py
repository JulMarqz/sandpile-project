
"""Command-line interface for the sandpile simulation."""

import random
import matplotlib.pyplot as plt

from sandpile import Sandpile
from relaxers import StackRelaxer
from sandpile_support.view import SandpileView


def main() -> None:
    """Run the sandpile simulation through the command-line interface.
    Handle user commands and invalid input."""

    while True:
        pile_type = input("Choose grid or random graph: ").strip().lower()

        try:
            if pile_type == "grid":
                rows = int(input("Enter number of rows: "))
                columns = int(input("Enter number of columns: "))
                pile = Sandpile.square_grid(rows, columns)
                break

            elif pile_type == "random graph":
                num_nodes = int(input("Enter number of nodes: "))
                mean_degree = float(input("Enter mean number of neighbours: "))
                seed = int(input("Enter seed: "))

                if not 0 < mean_degree < float("inf"):
                    raise ValueError("Invalid mean degree.")

                pile = Sandpile.random_graph(num_nodes, mean_degree, seed)
                break

            else:
                print("Invalid choice. Please try again.")

        except ValueError:
            print("Invalid value. Please try again.")

    relaxer = StackRelaxer()
    view = SandpileView(pile.positions, pile.thresholds, pile.neighbours)
    view.update(pile.heights, pile.grains_added,
                pile.grains_lost, pile.topplings)

    topplings_history: list[int] = []
    grains_lost_history: list[int] = []

    if pile_type == "random graph":
        print(f"Node numbers: 0 to {pile.size - 1}")
        print(f"Centre node: {pile.centre_node}")

    while True:
        command = input("Enter command: ").lower().split() # interactive CLI command input

        try:
            check_command(command, pile.size, pile_type)
        except ValueError as error:
            print(error)
            continue

        if command == ["quit"]:
            view.close()
            break

        elif command == ["help"]:
            print_help()

        elif command == ["history"]:
            if topplings_history == []:
                print("There is currently no history. Use 'run' or 'drop' first.")
            else:
                show_history(topplings_history, grains_lost_history)

        elif command[0] == "run":
            runN(pile, int(command[1]), relaxer, view,
                 topplings_history, grains_lost_history)
            print("Finished running cycles.")

        elif command[0] == "drop" and len(command) == 2:
            dropN(pile, int(command[1]), relaxer, view,
                  topplings_history, grains_lost_history)

        elif command[0] == "drop" and len(command) == 3:
            dropN_NODE(pile, int(command[1]), int(command[2]), relaxer,
                       view, topplings_history, grains_lost_history)

        elif command == ["reset"]:
            view.close()

            if pile_type == "grid":
                pile = Sandpile.square_grid(rows, columns)
            else:
                pile = Sandpile.random_graph(num_nodes, mean_degree, seed)

            reset(topplings_history, grains_lost_history)
            
            view = SandpileView(pile.positions, pile.thresholds, pile.neighbours)
            view.update(pile.heights, pile.grains_added,
                        pile.grains_lost, pile.topplings)

            
            print("Simulation has been reset.")

# Command validation
def check_command(command: list[str], size: int, pile_type: str) -> None:
    """Check whether command is valid for a sandpile with the given size and pile_type."""
   
    if not command:
        raise ValueError("Please enter a command.")

    if command in (["quit"], ["help"], ["history"], ["reset"]):
        return

    if command[0] == "run":
        if len(command) != 2:
            raise ValueError("Use run N.")

    elif command[0] == "drop":
        if pile_type == "grid" and len(command) != 2:
            raise ValueError("Use drop N for a grid.")

        if pile_type == "random graph" and len(command) != 3:
            raise ValueError("Use drop N NODE for a random graph.")

    else:
        raise ValueError("Invalid command. Please try again.")

    try:
        n = int(command[1])
        if len(command) == 3:
            node = int(command[2])
    except ValueError:
        raise ValueError("Invalid value. Please try again.")

    if n <= 0:
        raise ValueError("N must be positive.")

    if len(command) == 3 and (node < 0 or node >= size):
        raise ValueError("Invalid node number.")


def runN(pile: Sandpile, n: int, relaxer: StackRelaxer,
         view: SandpileView, topplings_history: list[int],
         grains_lost_history: list[int]) -> None:
    """Add n grains to random nodes, relaxing after each grain. Record the history and update the view."""

    # limit the number of view updates to at most 50
    step = max(1, (n + 49) // 50)

    for i in range(n):
        
        # choose random node and add one grain
        node = random.randrange(pile.size)
        pile.add_grain(node)

        # relax pile
        topplings, lost = pile.relax(relaxer)

        # record hisory 
        topplings_history.append(topplings)
        grains_lost_history.append(lost)

        # update the view regularly and after the final cycle
        if (i + 1) % step == 0 or i == n - 1:
            view.update(pile.heights, pile.grains_added,
                        pile.grains_lost, pile.topplings)


def dropN(pile: Sandpile, n: int, relaxer: StackRelaxer,
          view: SandpileView, topplings_history: list[int],
          grains_lost_history: list[int]) -> None:
    """Drop n grains on the centre node of the given grid."""

    dropN_NODE(pile, n, pile.centre_node, relaxer, view,
               topplings_history, grains_lost_history)


def dropN_NODE(pile: Sandpile, n: int, node: int,
               relaxer: StackRelaxer, view: SandpileView,
               topplings_history: list[int],
               grains_lost_history: list[int]) -> None:
    """Drop n grains on the specified node of the given pile."""

    # calculate the batch size
    step = max(1, (n + 49) // 50)

    for i in range(0, n, step):
        
        # add grains in batches
        for _ in range(min(step, n - i)):
            pile.add_grain(node)

        # relax pile
        topplings, lost = pile.relax(relaxer)

        # record history
        topplings_history.append(topplings)
        grains_lost_history.append(lost)

        # update view
        view.update(pile.heights, pile.grains_added,
                    pile.grains_lost, pile.topplings)


def history(topplings_history: list[int],
            grains_lost_history: list[int]) -> None:
    """Plot topplings and lost grains from the history lists."""

    plt.figure()

    plt.subplot(2, 1, 1)
    plt.plot(topplings_history)
    plt.xlabel("Cycle")
    plt.ylabel("Topplings")

    plt.subplot(2, 1, 2)
    plt.plot(grains_lost_history)
    plt.xlabel("Cycle")
    plt.ylabel("Lost grains")

    plt.tight_layout()
    plt.show(block=False)
    plt.pause(0.05)


def print_help() -> None:
    """Print the available commands."""

    print("run N - Run N cycles with random grain additions.")
    print("drop N - Drop N grains on the centre node of a grid.")
    print("drop N NODE - Drop N grains on a node in a random graph.")
    print("history - Display the history plots.")
    print("reset - Create a new empty sandpile with the same parameters.")
    print("help - Display available commands.")
    print("quit - Close the view and exit the program.")


def reset(topplings_history: list[int],
          grains_lost_history: list[int]) -> None:
    """Clear both history lists."""

    topplings_history.clear()
    grains_lost_history.clear()


if __name__ == "__main__":
    main()