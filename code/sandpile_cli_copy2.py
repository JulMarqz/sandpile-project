
"""
Command-line interface for the Abelian sandpile simulation.
"""

import random
import matplotlib.pyplot as plt
from sandpile_support.view import SandpileView
import sandpile as sandpile

def main() -> None:
    """Initialize the sandpile simulation and handle user commands"""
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
    rows = ask_grid_size("rows")
    columns = ask_grid_size("columns")

    
    # Empty pile, counters at zero, empty histories and the view
    pile = sandpile.create_pile(rows, columns)
    grains_added = 0
    grains_lost = 0
    topplings = 0
    toppling_history: list[int] = []
    lost_history: list[int] = []
    view = SandpileView(rows, columns)
    view.update(pile, grains_added, grains_lost, topplings)

    show_help()

    while True:
        parts = input("\nCommand: ").strip().lower().split()

        if len(parts) == 0:
            continue

        command = parts[0]

        if command == "quit" and len(parts) == 1:
            quit_simulation(view)
            break

        elif command == "help" and len(parts) == 1:
            show_help()

        elif command == "reset" and len(parts) == 1:
            pile, grains_added, grains_lost, topplings = reset_simulation(
                rows, columns, toppling_history, lost_history, view
            )
            print("Simulation reset.")

        elif command == "history" and len(parts) == 1:
            show_history(toppling_history, lost_history)

        elif command == "run":
            if len(parts) != 2:
                print("Use: run N (example: run 100)")
            else:
                n = parse_int(parts[1], "N")
                if n is not None:
                    grains_added, grains_lost, topplings = runN(
                        pile, n, toppling_history, lost_history, view,
                        grains_added, grains_lost, topplings
                    )

        else:
            print("Unknown command. Type 'help'.")



################## Functions to ask for rows and columns #######################################

def ask_grid_size(label: str) -> int:
    """Keep asking until the user enters a positive whole number. """
    while True:
        text = input(f"\nPlease enter the number of {label} to create the grid of the sandpile:\n")
        number = parse_int(text, label)
        if number is not None:
            return number          

def parse_int(text: str, label: str) -> int | None:
    """ Convert text to a positive integer, or print a message and return None.

    >>> parse_int("7", "rows")
    7
    >>> parse_int("abc", "rows")
    <BLANKLINE>
    This is not a number.
    >>> parse_int("-3", "columns")
    <BLANKLINE>
    The number of columns must be positive.
    """

    try:
        number = int(text)
    except ValueError:
        print("\nThis is not a number.")
        return None   
    if number <= 0:
        print(f"\nThe number of {label} must be positive.")
        return None             
    return number


def show_help() -> None:
    """ Prints the five commands 
    
    >>> show_help()
    <BLANKLINE>
    These are the five commands for the program:
    <BLANKLINE>
    run N   - Run N random cycles
    history - Show history graphs
    reset   - Reset the simulation
    help    - Show commands
    quit    - Exit the program
    """
    print("\nThese are the five commands for the program:\n")
    print("run N   - Run N random cycles")
    print("history - Show history graphs")
    print("reset   - Reset the simulation")
    print("help    - Show commands")
    print("quit    - Exit the program")

############## for simulation ###################
def runN(pile: sandpile.Pile, 
         n: int, 
         toppling_history: list[int], 
         lost_history: list[int], 
         view: SandpileView,
         grains_added: int,
         grains_lost: int,
         topplings: int,
) -> tuple[int, int, int]:
    """Run n random-addition cycles, update the view and return the counters.

    Each cycle adds one grain at a random cell, relaxes the pile and appends
    the cycle's topplings and lost grains to the two histories. The view is
    updated once after the last cycle. Returns the new values of
    (grains_added, grains_lost, topplings).

    On a 1 x 1 pile the fourth grain topples once and loses four grains:

    >>> pile = sandpile.create_pile(1, 1)
    >>> toppling_history = []
    >>> lost_history = []
    >>> view = SandpileView(1, 1)
    >>> runN(pile, 4, toppling_history, lost_history, view, 0, 0, 0)
    (4, 4, 1)
    >>> toppling_history, lost_history
    ([0, 0, 0, 1], [0, 0, 0, 4])
    >>> pile
    [[0]]
    >>> view.close()
    """
    rows = len(pile)
    columns = len(pile[0])

    for _ in range(n):
        row = random.randrange(rows)
        column = random.randrange(columns)

        sandpile.add_grain(pile, row, column)
        cycle_topplings, cycle_lost = sandpile.relax(pile)

        grains_added += 1
        topplings += cycle_topplings
        grains_lost += cycle_lost
        toppling_history.append(cycle_topplings)
        lost_history.append(cycle_lost)

    view.update(pile, grains_added, grains_lost, topplings)
    return grains_added, grains_lost, topplings


def show_history(
        toppling_history:list[int], 
        lost_history:list[int]
        ) -> None:
    """Display graphs of topplings and grains lost per cycle.
    Print a message if no simulation history is available.

    >>> show_history([], [])
    No history yet. Try: run 100
    """

    if len(toppling_history) == 0:
        print("No history yet. Try: run 100")
        return

    # Cycle numbers start at 1
    cycles = range(1, len(toppling_history) + 1)

    fig = plt.figure("Sandpile History", figsize=(10, 7))
    fig.clf()
    ax1, ax2 = fig.subplots(2, 1, sharex=True)

    ax1.plot(cycles, toppling_history, "k-", label="Topplings")
    ax1.set_title("Avalanche size: topplings per cycle")
    ax1.set_ylabel("Number of topplings")
    ax1.grid(True, color="lightgray")
    ax1.legend(loc="upper right")

    ax2.plot(cycles, lost_history, "k--", label="Grains lost")
    ax2.set_title("Boundary losses: grains lost per cycle")
    ax2.set_ylabel("Number of grains lost")
    ax2.set_xlabel("Cycle number (one grain added per cycle)")
    ax2.grid(True, color="lightgray")
    ax2.legend(loc="upper right")

    fig.suptitle("Sandpile History")
    fig.tight_layout()

    plt.show(block=False)
    plt.pause(0.1)

def reset_simulation(
        rows:int, 
        columns:int, 
        toppling_history:list[int], 
        lost_history:list[int], 
        view: SandpileView
) -> tuple[sandpile.Pile, int, int, int]:
    """ New empty pile, totals set to 0, histories cleared, view.updated() with zeros
    
    >>> toppling_history = [1, 2]
    >>> lost_history = [0, 1]
    >>> view = SandpileView(2, 2)
    >>> reset_simulation(2, 2, toppling_history, lost_history, view)
    ([[0, 0], [0, 0]], 0, 0, 0)
    >>> toppling_history, lost_history
    ([], [])
    >>> view.close()
    """

    toppling_history.clear()
    lost_history.clear()
    pile = sandpile.create_pile(rows, columns)
    view.update(pile, 0, 0, 0)
    return pile, 0, 0, 0

def quit_simulation(view: SandpileView) -> None:
    """ Close the sandpile view and all history plots
    
    >>> view = SandpileView(1, 1)
    >>> quit_simulation(view)
    Goodbye!
    """
    print("Goodbye!")
    view.close()
    plt.close("all")

if __name__ == "__main__":
    main()