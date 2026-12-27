"""Check the user's input. Only ask_int and ask_float ask for input."""

import math


def parse_n(text: str) -> int:
    """Convert text to a positive integer."""

    try:
        n = int(text)
    except ValueError:
        raise ValueError("N must be an integer.") from None

    if n <= 0:
        raise ValueError("N must be positive.")

    return n


def parse_node(text: str, size: int) -> int:
    """Convert text to a node number in the pile."""

    try:
        node = int(text)
    except ValueError:
        raise ValueError("The node number must be an integer.") from None

    if node < 0 or node >= size:
        raise ValueError(f"Node number must be between 0 and {size - 1}.")

    return node


def parse_command(text: str, size: int, pile_type: str) -> tuple[str, int | None, int | None]:
    """Return the command name, n and node of a command. n and node are None if they are not used."""

    words = text.split()

    if not words:
        raise ValueError("Please enter a command.")

    command_name = words[0]

    if command_name == "run":
        if len(words) != 2:
            raise ValueError("Use run N.")
        command_name, n_text = words
        return command_name, parse_n(n_text), None

    elif command_name == "drop" and pile_type == "grid":
        if len(words) != 2:
            raise ValueError("Use drop N for a grid.")
        command_name, n_text = words
        return command_name, parse_n(n_text), None

    elif command_name == "drop":
        if len(words) != 3:
            raise ValueError("Use drop N NODE for a random graph.")
        command_name, n_text, node_text = words
        return command_name, parse_n(n_text), parse_node(node_text, size)

    elif command_name in ("quit", "help", "history", "reset"):
        if len(words) != 1:
            raise ValueError(f"Use {command_name} without arguments.")
        return command_name, None, None

    else:
        raise ValueError("Invalid command. Type 'help'.")


def ask_int(label: str) -> int:
    """Keep asking until the user enters an integer."""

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
