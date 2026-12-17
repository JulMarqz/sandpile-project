import time
import tracemalloc
from relaxers import Relaxer, StackRelaxer, ScanRelaxer
from sandpile import Sandpile
import matplotlib.pyplot as plt


def sandpile_object(grains: int, size: int) -> Sandpile:
    """ Creates a sandpile object and adds grains to the centre node
        size are the sides of the grid  """
    pile = Sandpile.square_grid(size, size)
    centre = pile.centre_node
    [pile.add_grain(centre) for _ in range(grains)]  # add grains to center node.
    return pile

def random_graph_object(grains: int, size: int) -> Sandpile:
    """ Creates a random graph with size nodes and adds grains to its centre node.
        Here size is number of nodes and not the sides of the grid """
    pile = Sandpile.random_graph(size, 6, seed=1)
    centre = pile.centre_node
    [pile.add_grain(centre) for _ in range(grains)]
    return pile

def time_complexity(relaxer: Relaxer, settings: list[tuple[int, int]], make_pile = sandpile_object) -> tuple[list, list, list]:
    """ Calculates the time complexity for the fastest of 3 runs for each (grains, size) pair """
    times = []
    number_of_topplings = []
    number_of_lost_grains = []
    for grains, size in settings:
        run_times = []  # reset once per setting
        for _ in range(3):  # we run three times for each and keep the fastest one
            pile = make_pile(grains, size)
            t1 = time.perf_counter()
            topplings, lost_grains = pile.relax(relaxer)
            t2 = time.perf_counter()
            run_times.append(t2 - t1)
        times.append(min(run_times))  # take the fastest out of the three
        number_of_topplings.append(topplings)
        number_of_lost_grains.append(lost_grains)
    return times, number_of_topplings, number_of_lost_grains


def memory_complexity(relaxer: Relaxer, settings: list[tuple[int, int]],
                      make_pile=sandpile_object) -> list:
    """ Calculates the peak memory in KiB for each (grains, size) pair """
    peak_memory = []
    for grains, size in settings:
        pile = make_pile(grains, size)
        tracemalloc.start()
        pile.relax(relaxer)
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peak_memory.append(peak / 1024)  # KiB
    return peak_memory


def ratios(values: list) -> list:
    """Return each value divided by the one before it. The first has no ratio."""
    result = ["-"]
    for i in range(1, len(values)):
        result.append(round(values[i] / values[i - 1], 2))
    return result


def print_time_table(settings: list[tuple[int, int]], times: list[float],
                     topplings: list[int], lost_grains: list[int]) -> None:
    """ Prints the time complexity table from already measured results """
    print(f"{'grains':>7} {'size':>5} {'topplings':>10} {'ratio':>6} {'lost_grains':>12} {'time (s)':>10} {'ratio':>6}")
    for (g, size), top, top_ratio, lost, t, t_ratio in zip(settings, topplings, ratios(topplings),
                                                          lost_grains, times, ratios(times)):
        print(f"{g:>7} {size:>5} {top:>10} {top_ratio:>6} {lost:>12} {t:>10.4f} {t_ratio:>6}")
    print()


def print_memory_table(settings: list[tuple[int, int]], peak_memory: list[float]) -> None:
    """ Prints the memory complexity table from already measured results """
    print(f"{'grains':>7} {'size':>5} {'peak KiB':>10} {'ratio':>6}")
    for (g, size), pk, pk_ratio in zip(settings, peak_memory, ratios(peak_memory)):
        print(f"{g:>7} {size:>5} {pk:>10.2f} {pk_ratio:>6}")
    print()


def compare_relaxers(title: str, settings: list[tuple[int, int]], make_pile = sandpile_object) -> None:
    """ Measures time and memory complexity of ScanRelaxer and StackRelaxer for each
    (grains, size) setting, and prints how many times slower / more memory one uses. """

    scan_times = time_complexity(ScanRelaxer(), settings, make_pile)[0] # returns times only
    stack_times = time_complexity(StackRelaxer(), settings, make_pile)[0]
    scan_memories = memory_complexity(ScanRelaxer(), settings, make_pile)
    stack_memories = memory_complexity(StackRelaxer(), settings, make_pile)

    print(f"--- {title} ---")
    for (grains, size), scan_time, stack_time, scan_memory, stack_memory in zip(settings, scan_times, stack_times, scan_memories, stack_memories):

        print(f"{grains} grains, size {size}")
        print(f"time (s):     scan {scan_time:.4f}   stack {stack_time:.4f}")

        if scan_time > stack_time:
            print(f"Scan is {scan_time / stack_time:.1f} times slower")
        else:
            print(f"Stack is {stack_time / scan_time:.1f} times slower")
        print(f"memory (KiB): scan {scan_memory:.2f}   stack {stack_memory:.2f}")

        if stack_memory > scan_memory:
            print(f"Stack uses {stack_memory / scan_memory:.1f} times more memory\n")
        else:
            print(f"Scan uses {scan_memory / stack_memory:.1f} times more memory\n")


def generate_plot(title: str, x: list[int], x_label: str,
                  scan_times: list[float], stack_times: list[float],
                  scan_memory: list[float], stack_memory: list[float]) -> None:
    
    """ Shows time (left) and peak memory (right) of both relaxers against x. """
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))

    ax[0].plot(x, scan_times, marker="o", label="scan")
    ax[0].plot(x, stack_times, marker="o", label="stack")
    ax[0].set_title("Time complexity")
    ax[0].set_xlabel(x_label)
    ax[0].set_ylabel("Time (s)")
    ax[0].set_xticks(x)
    ax[0].grid(True, linestyle="--", alpha=0.6)
    ax[0].legend()

    ax[1].plot(x, scan_memory, marker="o", label="scan")
    ax[1].plot(x, stack_memory, marker="o", label="stack")
    ax[1].set_title("Memory complexity")
    ax[1].set_xlabel(x_label)
    ax[1].set_ylabel("Peak memory (KiB)")
    ax[1].set_xticks(x)
    ax[1].grid(True, linestyle="--", alpha=0.6)
    ax[1].legend()

    fig.suptitle(title)
    plt.tight_layout()
    plt.show(block=False)


if __name__ == '__main__':

    step2 = [(500, 61), (1000, 61), (2000, 61), (4000, 61)]
    step3 = [(1000, 31), (1000, 61), (1000, 121)]

    # Step 2: fixed 61 x 61 grid, doubling the grains
    scan_times, scan_topplings, scan_lost = time_complexity(ScanRelaxer(), step2)
    stack_times, stack_topplings, stack_lost = time_complexity(StackRelaxer(), step2)
    scan_memory = memory_complexity(ScanRelaxer(), step2)
    stack_memory = memory_complexity(StackRelaxer(), step2)

    print("--- Fixed grid size 61 x 61, doubling the grains ---")
    print("Time complexity: scan")
    print_time_table(step2, scan_times, scan_topplings, scan_lost)
    print("Time complexity: stack")
    print_time_table(step2, stack_times, stack_topplings, stack_lost)
    print("Memory complexity: scan")
    print_memory_table(step2, scan_memory)
    print("Memory complexity: stack")
    print_memory_table(step2, stack_memory)

    generate_plot("Step 2: 61 x 61 grid, doubling the grains",
                  [grains for grains, size in step2], "Grains",
                  scan_times, stack_times, scan_memory, stack_memory)

    # Step 3: fixed 1000 grains, doubling the grid size
    scan_times, scan_topplings, scan_lost = time_complexity(ScanRelaxer(), step3)
    stack_times, stack_topplings, stack_lost = time_complexity(StackRelaxer(), step3)
    scan_memory = memory_complexity(ScanRelaxer(), step3)
    stack_memory = memory_complexity(StackRelaxer(), step3)

    print("---- Grid sizes 31, 61, 121, fixed 1000 grains ----")
    print("Time complexity: scan")
    print_time_table(step3, scan_times, scan_topplings, scan_lost)
    print("Time complexity: stack")
    print_time_table(step3, stack_times, stack_topplings, stack_lost)
    print("Memory complexity: scan")
    print_memory_table(step3, scan_memory)
    print("Memory complexity: stack")
    print_memory_table(step3, stack_memory)

    generate_plot("Step 3: 1000 grains, doubling the grid size",
                  [size for grains, size in step3], "Grid size",
                  scan_times, stack_times, scan_memory, stack_memory)

    # Comparison: random graph vs grid
    compare_relaxers("Random graph, 2000 nodes, 500 grains", [(500, 2000)], random_graph_object)
    compare_relaxers("61 x 61 grid, 1000 grains", [(1000, 61)], sandpile_object)

    plt.show()
