
"""
Command-line interface for the Abelian sandpile simulation.
"""

import random
import matplotlib.pyplot as plt
from sandpile_support.view import SandpileView
import sandpile as sandpile

def main() -> None:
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

    help()

################## Functions to ask for rows and columns #######################################

def ask_grid_size(label: str) -> int:
    """Keep asking until the user enters a positive whole number. """
    while True:
        text = input(f"\nPlease enter the number of {label} to create the grid of the sandpile:\n")
        number = parse_int(text, label)
        if number is not None:
            return number          

def parse_int(text: str, label: str) -> int | None:
    """ Parses the input from user to text """
    try:
        number = int(text)
    except ValueError:
        print("\nThis is not a number.")
        return None   
    if number <= 0:
        print(f"\nThe number of {label} must be positive.")
        return None             
    return number


def help() -> None:
    """ Prints the five commands """
    print("These are the five commands for the program:\n")
    print("run N   - Run N random cycles")
    print("history - Show history graphs")
    print("reset   - Reset the simulation")
    print("help    - Show commands")
    print("quit    - Exit the program")

############## for simulation ###################
def runN():
    ...

def show_history():
    """ Repeats N times: random.randrange(rows) and random.randrange(columns), 
     then add_grain, then relax, update the totals and histories. After the loop, call view.update(pile, grains_added, grains_lost, topplings) once"""
    ...

def reset():
    """ New empty pile, totals set to 0, histories cleared, view.updated() with zeros"""
    ...

def quit():
    """ Quits the program. view.close() -> break()"""
    ...

if __name__ == "__main__":
    main()