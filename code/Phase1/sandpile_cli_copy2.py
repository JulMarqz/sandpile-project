"""
Command-line interface for the Abelian sandpile simulation.
"""

import random
import matplotlib.pyplot as plt
import sandpile as sp
from sandpile_support.view import SandpileView

Pile = list[list[int]]


def main() -> None:
    """Initialize the sandpile simulation and handle user commands."""

    # Welcome message
    print(
        "This program simulates the Abelian Sandpile.\n"
        "\n"
        "The program creates an empty grid. Grains of sand are dropped randomly onto cells in this grid.\n"
        "When a cell holds four or more grains, it topples (loses four grains)\n"
        "and gives one to each of its neighbours (north, south, east and west).\n"
        "This can make the neighbours topple too.\n"
        "Grains that fall off the edge of the grid are lost.\n"
        "\n"
        "The pile settles once no cell has four or more grains."
    )

    # Ask the user for rows and columns
    rows = ask_int("rows")
    columns = ask_int("columns")

    # Create the sandpile grid
    pile = sp.create_pile(rows, columns)

    # Create the counters and histories
    grains_added, grains_lost, topplings = 0, 0, 0
    toppling_history: list[int] = []
    lost_history: list[int] = []

    # Create the sandpile view
    view = SandpileView(rows, columns)
    view.update(pile, grains_added, grains_lost, topplings)

    # Commands from user
    print_help()

    while True:
        parts = input("\nCommand: ").strip().lower().split()

        if len(parts) == 0:
            continue

        command = parts[0]

        if command == "quit" and len(parts) == 1:
            quit_simulation(view)
            break

        elif command == "help" and len(parts) == 1:
            print_help()

        elif command == "run":
            if len(parts) != 2:
                print("Use: run N (example: run 100)")
            else:
                cycles = parse_int(parts[1])

                if cycles is not None:
                    grains_added, grains_lost, topplings = runN(
                        cycles, pile, view,
                        grains_added, grains_lost, topplings,
                        toppling_history, lost_history
                    )

        elif command == "history" and len(parts) == 1:
            show_history(toppling_history, lost_history)

        elif command == "reset" and len(parts) == 1:
            grains_added, grains_lost, topplings = reset_simulation(
                pile, toppling_history, lost_history, view
            )

        else:
            print("Unknown command. Type 'help'.")


# Functions to parse text to int

def ask_int(label: str) -> int:
    """Keep asking until the user enters a positive whole number."""

    while True:
        text = input(f"\nPlease enter the number of {label}\n")
        number = parse_int(text)

        if number is not None:
            return number


def parse_int(text: str) -> int | None:
    """Convert text to a positive integer or return None if invalid.

    >>> parse_int("7")
    7
    >>> parse_int("abc")
    <BLANKLINE>
    This is not a number.
    >>> parse_int("-3")
    <BLANKLINE>
    The number must be positive.
    >>> parse_int("0")
    <BLANKLINE>
    The number must be positive.
    """

    try:
        number = int(text)
    except ValueError:
        print("\nThis is not a number.")
        return None

    if number <= 0:
        print("\nThe number must be positive.")
        return None

    return number


# Helper function

def print_help() -> None:
    """Print the five available commands.

    >>> print_help()
    These are the five commands for the program:
    run N   - Run N random cycles
    history - Show history graphs
    reset   - Reset the simulation
    help    - Show commands
    quit    - Exit the program
    """

    print("These are the five commands for the program:")
    print("run N   - Run N random cycles")
    print("history - Show history graphs")
    print("reset   - Reset the simulation")
    print("help    - Show commands")
    print("quit    - Exit the program")


# Functions for running cycles and showing history graphs

def runN(
    cycles: int,
    pile: Pile,
    view: SandpileView,
    grains_added: int,
    grains_lost: int,
    topplings: int,
    toppling_history: list[int],
    lost_history: list[int]
) -> tuple[int, int, int]:
    """Run random-addition cycles and update the cumulative counters.

    Add one grain to a random cell in each cycle, relax the pile
    and record the number of topplings and lost grains.

    Update the view every tenth cycle and after the final cycle.
    Return the updated counters.

    >>> pile = sp.create_pile(1, 1)
    >>> toppling_history = []
    >>> lost_history = []
    >>> view = SandpileView(1, 1)
    >>> runN(4, pile, view, 0, 0, 0, toppling_history, lost_history)
    (4, 4, 1)
    >>> toppling_history, lost_history
    ([0, 0, 0, 1], [0, 0, 0, 4])
    >>> pile
    [[0]]
    >>> view.close()
    """

    rows = len(pile)
    columns = len(pile[0])

    for i in range(cycles):

        # Choose a random cell
        row = random.randrange(rows)
        column = random.randrange(columns)

        # Add one grain
        sp.add_grain(pile, row, column)
        grains_added += 1

        # Relax the pile
        number_of_topplings, number_of_lost_grains = sp.relax(pile)

        # Update cumulative counters
        topplings += number_of_topplings
        grains_lost += number_of_lost_grains

        # Update histories
        toppling_history.append(number_of_topplings)
        lost_history.append(number_of_lost_grains)

        # Update every tenth cycle, except the final cycle
        if (i + 1) % 10 == 0 and i + 1 != cycles:
            view.update(pile, grains_added, grains_lost, topplings)

    # Update the view after the final cycle
    view.update(pile, grains_added, grains_lost, topplings)

    return grains_added, grains_lost, topplings


def show_history(
    toppling_history: list[int],
    lost_history: list[int]
) -> None:
    """Plot topplings and lost grains for every cycle.

    Print a message if no simulation history is available.

    >>> show_history([], [])
    There is currently no history. Use the command 'run N' first.
    """

    if len(toppling_history) == 0:
        print("There is currently no history. Use the command 'run N' first.")
        return

    cycles = range(1, len(toppling_history) + 1)

    fig = plt.figure("Sandpile History", figsize=(10, 7))
    fig.clf()

    ax1, ax2 = fig.subplots(2, 1, sharex=True)

    # Topplings
    ax1.plot(cycles, toppling_history, "k-")
    ax1.set_title("Avalanche size: topplings per cycle")
    ax1.set_ylabel("Number of topplings")
    ax1.grid(True, color="lightgray")

    # Grains lost
    ax2.plot(cycles, lost_history, "k--")
    ax2.set_title("Boundary losses: grains lost per cycle")
    ax2.set_ylabel("Number of grains lost")
    ax2.set_xlabel("Cycle number")
    ax2.grid(True, color="lightgray")

    fig.suptitle("Sandpile History")
    fig.tight_layout()

    # Display without blocking the terminal
    plt.show(block=False)
    plt.pause(0.1)


# Functions for resetting the simulation

def clear_pile(pile: Pile) -> None:
    """Clear all pile entries to zero.

    >>> pile = [[1, 2], [3, 0]]
    >>> clear_pile(pile)
    >>> pile
    [[0, 0], [0, 0]]
    """

    for row in pile:
        for j in range(len(row)):
            row[j] = 0


def reset_simulation(
    pile: Pile,
    toppling_history: list[int],
    lost_history: list[int],
    view: SandpileView
) -> tuple[int, int, int]:
    """Clear the pile and histories, reset counters and update the view.

    Return the three reset counters.

    >>> pile = [[1, 2], [3, 0]]
    >>> toppling_history = [1, 2]
    >>> lost_history = [0, 1]
    >>> view = SandpileView(2, 2)
    >>> reset_simulation(pile, toppling_history, lost_history, view)
    Simulation has been reset.
    (0, 0, 0)
    >>> pile
    [[0, 0], [0, 0]]
    >>> toppling_history, lost_history
    ([], [])
    >>> view.close()
    """

    clear_pile(pile)

    toppling_history.clear()
    lost_history.clear()

    grains_added, grains_lost, topplings = 0, 0, 0

    view.update(pile, grains_added, grains_lost, topplings)

    print("Simulation has been reset.")

    return grains_added, grains_lost, topplings


# Function for quitting the simulation

def quit_simulation(view: SandpileView) -> None:
    """Close the sandpile view and all history plots.

    >>> view = SandpileView(1, 1)
    >>> quit_simulation(view)
    Goodbye!
    """

    print("Goodbye!")
    view.close()
    plt.close("all")


if __name__ == "__main__":
    main()