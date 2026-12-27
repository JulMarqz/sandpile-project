
"""Command-line interface for the sandpile simulation."""

import random
import math
import matplotlib.pyplot as plt

from sandpile import Sandpile
from relaxers import Relaxer, ScanRelaxer, StackRelaxer
from sandpile_support.view import SandpileView


def main() -> None:
    """Run the sandpile simulation through the command-line interface."""

    print_welcome()


    # create the sandpile
    while True:
        pile_type = ask_pile_type()
        parameters = ask_parameters(pile_type)

        try:
            pile = build_pile(parameters)
            break
        except ValueError as error:
            print(error)

    relaxer = ask_relaxer()
    print(f"Selected relaxer: {relaxer.name}")
    view = new_view(pile)

    topplings_history: list[int] = []
    grains_lost_history: list[int] = []

    if pile_type == "random graph":
        print(f"Node numbers: 0 to {pile.size - 1}")
        print(f"Centre node: {pile.centre_node}")

    print_help()


    # commands from user
    while True:
        command = input("\nEnter command: ").strip().lower().split()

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
            show_history(topplings_history, grains_lost_history)

        elif command[0] == "run":
            runN(pile, int(command[1]), relaxer, view, topplings_history, grains_lost_history)
            print("Finished running cycles.")

        elif command[0] == "drop" and len(command) == 2:
            dropN(pile, int(command[1]), relaxer, view, topplings_history, grains_lost_history)

        elif command[0] == "drop" and len(command) == 3:
            dropN_NODE(pile, int(command[1]), int(command[2]), relaxer, view, topplings_history, grains_lost_history)
                
        elif command == ["reset"]:
            pile, view = reset_pile(parameters, view)
            clear_history(topplings_history, grains_lost_history)
            print("Simulation has been reset.")


# welcome message and available commands  
def print_welcome() -> None:
    """Introduce the sandpile simulation."""

    print(
        "Welcome to the Abelian Sandpile simulation!\n"
        "\n"
        "The program creates an empty sandpile on a grid "
        "or a random graph.\n"
        "Grains can be added to the nodes of the sandpile.\n"
        "When a node reaches its threshold, it topples and "
        "distributes grains to its neighbours.\n"
        "Grains that are sent through sink edges are lost.\n"
        "The pile settles when no nodes are unstable.\n"
    )

def print_help() -> None:
    """Print the available commands."""

    print("\nAvailable commands:")
    print("run N - Run N cycles with random grain additions.")
    print("drop N - Drop N grains on the centre node of a grid.")
    print("drop N NODE - Drop N grains on a node in a random graph.")
    print("history - Display the history plots.")
    print("reset - Create a new empty sandpile with the same parameters.")
    print("help - Display available commands.")
    print("quit - Close the view and exit the program.")


# user input and sandpile creation
def ask_pile_type() -> str:
    """Ask the user which type of sandpile to create."""

    print("\nChoose a sandpile structure:\n"
        "Grid - A rectangular arrangement of nodes, where each node "
        "can have up to four neighbours.\n"
        "Random graph - An irregular network of randomly positioned "
        "nodes with varying numbers of neighbours.\n")

    while True:
        pile_type = input("\nType 'grid' or 'random graph': ").strip().lower()

        if pile_type in ("grid", "random graph"):
            return pile_type

        print("Invalid choice. Type 'grid' or 'random graph'")

def ask_int(label: str) -> int:
    """keep asking until the user enters an integer"""

    while True:
        try:
            return int(input(f"Enter {label}: ").strip())
        except ValueError:
            print(f"{label.capitalize()} must be an integer.")

def ask_float(label: str) -> float:
    """Keep asking until the user enters a finite number."""

    while True:
        try:
            value = float(input(f"Enter {label}: "))

            if not math.isfinite(value):
                raise ValueError
            return value

        except ValueError:
            print(f"{label.capitalize()} must be a finite number.")

def ask_parameters(pile_type: str) -> tuple[int, int] | tuple[int, float, int]:
    """Ask for the parameters required to create the sandpile."""
        
    if pile_type == "grid":
        rows = ask_int("number of rows")
        columns = ask_int("number of columns")

        return rows, columns

    else:
        num_nodes = ask_int("number of nodes")
        mean_degree = ask_float("mean number of neighbours")
        seed = ask_int("seed")

        return num_nodes, mean_degree, seed

def ask_relaxer() -> Relaxer:
    """Ask the user which relaxation algorithm to use."""

    print("\nChoose a relaxation algorithm:\n"
        "Stack - Keeps track of unstable nodes using a stack. "
        "Generally faster, but requires additional memory.\n"
        "Scan - Searches through the nodes for unstable nodes. "
        "Generally slower, but requires less additional memory.\n"
        "\n"
        "Both algorithms produce the same stable sandpile.\n")

    while True:
        choice = input("Type 'stack' or 'scan' (press Enter for stack): ").strip().lower()

        if choice == "" or choice == "stack":
            return StackRelaxer()

        elif choice == "scan":
            return ScanRelaxer()

        else:
            print("Invalid choice. Type 'stack' or 'scan'.")

def build_pile(parameters: tuple[int, int] | tuple[int, float, int]) -> Sandpile:
    """Create a sandpile using the given parameters."""

    if len(parameters) == 2:
        rows, columns = parameters
        return Sandpile.square_grid(rows, columns)

    else:
        num_nodes, mean_degree, seed = parameters
        return Sandpile.random_graph(num_nodes, mean_degree, seed)


# view and reset functions
def new_view(pile: Sandpile) -> SandpileView:
    """Create and initialise the sandpile view"""

    view = SandpileView(pile.positions, pile.thresholds, pile.neighbours)

    view.update(pile.heights, pile.grains_added, pile.grains_lost, pile.topplings)

    return view

def reset_pile(parameters: tuple[int, int] | tuple[int, float, int],
               view: SandpileView) -> tuple[Sandpile, SandpileView]:
    """Create a new empty sandpile and view using the same parameters."""
        
    view.close()

    pile = build_pile(parameters)
    view = new_view(pile)
        
    return pile, view


def clear_history(topplings_history: list[int], grains_lost_history: list[int]) -> None:
    """Clear both history lists."""

    topplings_history.clear()
    grains_lost_history.clear()


# command validation
def check_command(command: list[str], size: int, pile_type: str) -> None:
    """Check whether command is valid. Raise ValueError if the commands or its arguments are invalid."""
   
    if not command:
        raise ValueError("Please enter a command.")

    check_arguments(command, pile_type)

    if command[0] in ("run", "drop"):
        check_values(command, size)

def check_arguments(command: list[str], pile_type: str) -> None:
    """Check the command name and number of arguments."""

    if command[0] in ("quit", "help", "history", "reset"):
        if len(command) != 1:
            raise ValueError(f"Use {command[0]} without arguments.")

    elif command[0] == "run":
        if len(command) != 2:
            raise ValueError("Use run N.")

    elif command[0] == "drop":
        if pile_type == "grid" and len(command) != 2:
            raise ValueError("Use drop N for a grid.")

        if pile_type == "random graph" and len(command) != 3:
            raise ValueError("Use drop N NODE for a random graph.")

    else:
        raise ValueError("Invalid command. Type 'help'.")

def check_values(command: list[str], size: int) -> None:
    """Check the number of grains and the node index."""

    try:
        n = int(command[1]) 
    except ValueError:
        raise ValueError("N must be an integer.") from None

    if n <= 0:
        raise ValueError("N must be positive.")

    if len(command) == 3:
        try:
            node = int(command[2])
        except ValueError:
            raise ValueError("The node number must be an integer.") from None

        if node < 0 or node >= size:
            raise ValueError(f"Node number must be between 0 and {size - 1}.")


# simulation functions
def runN(pile: Sandpile, n: int, relaxer: Relaxer,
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
            view.update(pile.heights, pile.grains_added, pile.grains_lost, pile.topplings)


def dropN(pile: Sandpile, n: int, relaxer: Relaxer, view: SandpileView, 
          topplings_history: list[int], grains_lost_history: list[int]) -> None:
    """Drop n grains on the centre node of the given grid."""

    dropN_NODE(pile, n, pile.centre_node, relaxer, view,
               topplings_history, grains_lost_history)


def dropN_NODE(pile: Sandpile, n: int, node: int, relaxer: Relaxer, 
               view: SandpileView, topplings_history: list[int],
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


# history plots
def show_history(topplings_history: list[int],
            grains_lost_history: list[int]) -> None:
    """Plot topplings and lost grains from the history lists."""

    if topplings_history == []:
        print("There is currently no history. Use 'run' or 'drop' first.")
        return

    cycles = range(1, len(topplings_history) + 1)

    plt.figure()

    plt.subplot(2, 1, 1)
    plt.plot(cycles, topplings_history)
    plt.xlabel("Cycle")
    plt.ylabel("Topplings")

    plt.subplot(2, 1, 2)
    plt.plot(cycles, grains_lost_history)
    plt.xlabel("Cycle")
    plt.ylabel("Lost grains")

    plt.tight_layout()
    plt.show(block=False)
    plt.pause(0.05)


if __name__ == "__main__":
    main()