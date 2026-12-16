import time
import tracemalloc
from relaxers import Relaxer, StackRelaxer, ScanRelaxer
from sandpile import Sandpile


def sandpile_object(grains: int, size: int) -> Sandpile:
    """ Creates a sandpile object and adds grains to the centre node"""
    pile = Sandpile.square_grid(size, size)
    centre = pile.centre_node
    [pile.add_grain(centre) for _ in range(grains)]  # add grains to center node.
    return pile

def random_graph_object(grains: int, size: int) -> Sandpile:
    """ Creates a random graph with size nodes and adds grains to its centre node """
    pile = Sandpile.random_graph(size, 6, seed=1)
    centre = pile.centre_node
    [pile.add_grain(centre) for _ in range(grains)]
    return pile

def time_complexity(relaxer: Relaxer, settings: list[tuple[int, int]],
                    make_pile=sandpile_object) -> tuple[list, list, list]:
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
        result.append(round(values[i] / values[i - 1], 1))
    return result


def print_time_table(relaxer: Relaxer, settings: list[tuple[int, int]], 
                     make_pile=sandpile_object) -> None:
    """ Prints the table for the time complexity """
    times, topplings, lost_grains = time_complexity(relaxer, settings, make_pile)

    print(f"{'grains':>7} {'size':>5} {'topplings':>10} {'ratio':>6} {'lost_grains':>12} {'time (s)':>10} {'ratio':>6}")

    for (g, size), top, top_ratio, lost, t, t_ratio in zip(settings, topplings, ratios(topplings), lost_grains, times, ratios(times)):
        print(f"{g:>7} {size:>5} {top:>10} {top_ratio:>6} {lost:>12} {t:>10.4f} {t_ratio:>6}")
        
    print()


def print_memory_table(relaxer: Relaxer, settings: list[tuple[int, int]], 
                       make_pile=sandpile_object) -> None:
    """ Prints the table for memory complexity """
    peak_memory = memory_complexity(relaxer, settings, make_pile)

    print(f"{'grains':>7} {'size':>5} {'peak KiB':>10} {'ratio':>6}")
    for (g, size), pk, pk_ratio in zip(settings, peak_memory, ratios(peak_memory)):
        print(f"{g:>7} {size:>5} {pk:>10.2f} {pk_ratio:>6}")

    print()


if __name__ == '__main__':
    step2 = [(500, 61), (1000, 61), (2000, 61), (4000, 61)]
    step3 = [(1000, 31), (1000, 61), (1000, 121)]

    # Step 2: fixed 61 x 61 grid, doubling the grains
    print("--- Step 2: fixed grid size 61 x 61, doubling the grains ---")
    for relaxer in (ScanRelaxer(), StackRelaxer()):
        print(f"Time complexity: {relaxer.name}")
        print_time_table(relaxer, step2)
        print(f"Memory complexity: {relaxer.name}")
        print_memory_table(relaxer, step2)

    # Step 3: doubling the grid size, fixed 1000 grains
    print("---- Step 3: grid sizes 31, 61, 121, fixed 1000 grains ----")
    for relaxer in (ScanRelaxer(), StackRelaxer()):
        print("Time complexity")
        print_time_table(relaxer, step3)
        print("Memory complexity")
        print_memory_table(relaxer, step3)


    ##################### Step 4 comparison analysis ####################################
    
    # Step 4: Slow-down: 61 x 61 grid with 1000 grains
    grid_scan_time = time_complexity(ScanRelaxer(), [(1000, 61)], sandpile_object)[0][0]
    grid_stack_time = time_complexity(StackRelaxer(), [(1000, 61)], sandpile_object)[0][0]
    grid_scan_memory = memory_complexity(ScanRelaxer(), [(1000, 61)], sandpile_object)[0]
    grid_stack_memory = memory_complexity(StackRelaxer(), [(1000, 61)], sandpile_object)[0]

    print("--- Slow-down: 61 x 61 grid, 1000 grains ---")
    print("----------- Time Complexity --------------")
    print(f"{'scan (s)':>10} {'stack (s)':>10}")
    print(f"{grid_scan_time:>10.4f} {grid_stack_time:>10.4f}")
    print(f"Scan is {grid_scan_time / grid_stack_time:.1f} times slower\n")
    print("----------- Memory Complexity ------------")
    print(f"{'scan (KiB)':>10} {'stack (KiB)':>11}")
    print(f"{grid_scan_memory:>10.2f} {grid_stack_memory:>11.2f}")
    print(f"Stack uses {grid_stack_memory / grid_scan_memory:.1f} times more memory\n")

    # Step 4, part 1: slow-down on the random graph with 2000 nodes and 500 grains
    random_scan_time = time_complexity(ScanRelaxer(), [(500, 2000)], random_graph_object)[0][0]
    random_stack_time = time_complexity(StackRelaxer(), [(500, 2000)], random_graph_object)[0][0]
    random_scan_memory = memory_complexity(ScanRelaxer(), [(500, 2000)], random_graph_object)[0]
    random_stack_memory = memory_complexity(StackRelaxer(), [(500, 2000)], random_graph_object)[0]

    print("--- Slow-down: random graph, 2000 nodes, 500 grains ---")
    print("----------- Time Complexity --------------")
    print(f"{'scan (s)':>10} {'stack (s)':>10}")
    print(f"{random_scan_time:>10.4f} {random_stack_time:>10.4f}")
    print(f"Scan is {random_scan_time / random_stack_time:.1f} times slower\n")
    print("----------- Memory Complexity ------------")
    print(f"{'scan (KiB)':>10} {'stack (KiB)':>11}")
    print(f"{random_scan_memory:>10.2f} {random_stack_memory:>11.2f}")
    print(f"Stack uses {random_stack_memory / random_scan_memory:.1f} times more memory\n")


