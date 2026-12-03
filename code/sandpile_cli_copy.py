<<<<<<< HEAD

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
=======

"""
Command-line interface for the Abelian sandpile simulation.
"""

import random
import matplotlib.pyplot as plt
import sandpile as sp
from sandpile_support.view import SandpileView

Pile = list[list[int]]


def main() -> None:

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

    # asks user for rows and columns to generate the empty grid
    rows = ask_int("rows")
    columns = ask_int("columns")

    # creating sandpile grid 
    pile = sp.create_pile(rows, columns)

    # Sandpile view object
    view = SandpileView(rows, columns) 

    grains_added, grains_lost, topplings = 0, 0, 0
    toppling_history, lost_history = [], []


    ####################################### commands from user ##############################################

    print_help()
      
    while True:
        # user enters one of the commands from help
        command = input("\nCommand: ").strip().lower()

        if command == "quit":
            view.close()
            break
        elif command == "help":
            print_help()
        elif command == "run": 
            cycles = ask_int("cycles")
            grains_added, grains_lost, topplings = runN(cycles, pile, view, rows, columns, grains_added, grains_lost, topplings, toppling_history, lost_history)
            print("Finished running cycles.")
        elif command == "history":
            if toppling_history == []:
                print("There is currently no history. Use the command 'run' first")
            else:
                show_history(toppling_history, lost_history)
        elif command == "reset":
            toppling_history.clear()
            lost_history.clear()
            grains_added, grains_lost, topplings = 0, 0, 0
            clear_pile(pile)
            print("Simulation has been reset.")
        else: 
            print("Unknown command. Type 'help'")



#################################################### functions ####################################################


# functions to parse text to int
def ask_int(label: str) -> int:
    """Keep asking until the user enters a positive whole number. """
    while True:
        text = input(f"\nPlease enter the number of {label}\n")
        number = parse_int(text)
        if number is not None:
            return number          


def parse_int(text: str) -> int | None:
    """ Parses the input from user to text """
    try:
        number = int(text)
    except ValueError:
        print("\nThis is not a number.")
        return None   
    if number <= 0:
        print(f"\nThe number must be positive.")
        return None             
    return number


# helper function
def print_help() -> None:
    """ Prints the five commands """
    print("These are the five commands for the program:\n")
    print("run     - Runs N random cycles")
    print("history - Show history graphs")
    print("reset   - Reset the simulation")
    print("help    - Show commands")
    print("quit    - Exit the program")



# functions for running cycles and showing history graph
def runN(cycles, pile, view, rows, columns, grains_added, grains_lost, topplings, toppling_history, lost_history) -> int:

    for i in range(cycles):
        # choose random cell
        row = random.randrange(rows)
        column = random.randrange(columns)

        #add one grain 
        sp.add_grain(pile, row, column)
        grains_added += 1

        # relax pile 
        number_of_topplings, number_of_lost_grains = sp.relax(pile)

        topplings += number_of_topplings
        grains_lost += number_of_lost_grains
        toppling_history.append(number_of_topplings)
        lost_history.append(number_of_lost_grains)

        if (i + 1) % 10 == 0: # update every 10th cycle
            view.update(pile, grains_added, grains_lost, topplings)

    view.update(pile, grains_added, grains_lost, topplings) # update view last cycle
    return grains_added, grains_lost, topplings

        
def show_history(toppling_history, lost_history):
    """ Plots topplings and lost grains for every cycle. """
    
    cycles = range(1, len(toppling_history) + 1)

    fig = plt.figure("Sandpile History", figsize=(10, 7))
    fig.clf()
    
    ax1, ax2 = fig.subplots(2, 1, sharex=True)

    # Topplings
    ax1.plot(cycles, toppling_history, "k-")
    ax1.set_ylabel("Topplings per cycle")
    ax1.grid(True, color="lightgray")

    # Grains lost
    ax2.plot(cycles, lost_history, "k--")
    ax2.set_ylabel("Grains lost per cycle")
    ax2.set_xlabel("Cycle number")
    ax2.grid(True, color="lightgray")

    fig.suptitle("Sandpile History")
    fig.tight_layout()

    # Display without blocking the terminal
    plt.show(block=False)
    plt.pause(0.1)


def clear_pile(pile) -> Pile:
    """ Clears all pile entries to 0 """
    for i in pile:
        for j in range(len(i)):
            i[j] = 0


if __name__ == "__main__":
>>>>>>> 633fdee40e2151cf28f863596c6580c5be480aeb
    main()