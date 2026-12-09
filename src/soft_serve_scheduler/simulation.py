import sys

from collections.abc import Callable, Iterator

# LEGEND:
# - arrival     -> arrival time (int, input/output)
# - burst       -> burst time (int, input/output)
# - completion  -> completion time (int, output)
# - turn_around -> turn around time (int, output)
# - waiting     -> waiting time (int, output)
type Process = dict[str, int]
type SimulatingProcess = dict[str, int | None]

# (cpu_time, algorithm's own state (must have current_process), owned process dictionary) -> return code
type Algorithm = Callable[[int, dict, list[Process]], int]

ALGORITHM_STEP_DONE = 0
ALGORITHM_STEP_NEXT_PROCESS = 1
ALGORITHM_STEP_TICK = 2


def iterate(processes: list[Process], algorithm: Algorithm) -> Iterator[tuple[int, int, list[SimulatingProcess]]]:
    """
    This is the iterator version of `run_simulation` where each tick will yield until
    all processes are done executing.

    Processes list passed through the iterator is passed by reference (not the `processes` argument).

    This function is useful, if you like to have a GUI with a step by step trace of what exactly
    happens on every process done by an algorithm.

    The yielded values are the following:
    - `current_time`: current time from the simulation, you cannot go backwards.
      (limitation of this function right now)
    - `current_process`: currently running process (may return -1 if it does nothing)
    - `process`: partial (or completed) process states
    """
    # TODO: find an optimized way to calculate arrival and burst times
    #       because it relies on running on a simulation, which it may take
    #       special computing resources.
    current_time = 0
    state = dict()

    # Have a deep copy of the processes because we're using it in a simulation
    # so some values may be mutated during that process.
    computed_processes = [p.copy() for p in processes]

    while True:
        # Pass the state and the array through reference so we don't have to do some
        # other stuff which we don't like, plus we're running it in a simulation.
        code = algorithm(current_time, state, computed_processes)
        should_yield = False
        if code == ALGORITHM_STEP_DONE:
            should_yield = True
        elif code == ALGORITHM_STEP_TICK:
            current_time += 1
            should_yield = True
        elif code == ALGORITHM_STEP_NEXT_PROCESS:
            continue
        else:
            print(f"unknown return code: {code}")
            sys.exit(1)

        if should_yield:
            # strip any extra fields that may compute from an algorithm
            yield current_time, state["current_process"], [_clean_process(p) for p in computed_processes]

        if code == ALGORITHM_STEP_DONE: break


def run_simulation(processes: list[Process], algorithm: Algorithm) -> list[Process]:
    last_item = None
    for _, _, computed_processes in iterate(processes, algorithm):
        last_item = computed_processes

    return last_item or [] # type: ignore


def _clean_process(process: Process) -> SimulatingProcess:
    """Removes any extra fields that may come depending on the algorithm used."""
    return {
        "arrival": process["arrival"],
        "burst": process["burst"],
        "completion": process["completion"] if "completion" in process else None,
        "turn_around": process["turn_around"] if "turn_around" in process else None,
        "waiting": process["waiting"] if "waiting" in process else None,
    }
