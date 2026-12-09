import sys

from collections.abc import Callable

# LEGEND:
# - arrival     -> arrival time (int, input/output)
# - burst       -> burst time (int, input/output)
# - completion  -> completion time (int, output)
# - turn_around -> turn around time (int, output)
# - waiting     -> waiting time (int, output)
type Process = dict[str, int]

# (cpu_time, algorithm's own state, owned process dictionary) -> return code
type Algorithm = Callable[[int, dict, list[Process]], int]

ALGORITHM_STEP_DONE = 0
ALGORITHM_STEP_NEXT_PROCESS = 1
ALGORITHM_STEP_TICK = 2

def run_simulation(processes: list[Process], algorithm: Algorithm) -> list[Process]:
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
        if code == ALGORITHM_STEP_DONE: break
        elif code == ALGORITHM_STEP_TICK:
            current_time += 1
            continue
        elif code == ALGORITHM_STEP_NEXT_PROCESS:
            continue
        else:
            print(f"unknown return code: {code}")
            sys.exit(1)
  
    # calculating turnarounds and waiting times because it is easy to compute
    # unlike completion huhuhuhu
    for idx, process in enumerate(processes):
        # normalize the completion field if it does not exist
        if not "completion" in computed_processes[idx]:
            print(f"[process {idx}] there's wrong with the algorithm, returning completion to 0")
            computed_processes[idx]["completion"] = 0

        arrival = process["arrival"]
        burst = process["burst"]
        completion = computed_processes[idx]["completion"]

        # our bursts are gone for computed_processes
        turn_around = completion - arrival
        waiting = turn_around - burst

        computed_processes[idx]["arrival"] = arrival
        computed_processes[idx]["burst"] = burst
        computed_processes[idx]["turn_around"] = turn_around
        computed_processes[idx]["waiting"] = waiting

    return computed_processes
