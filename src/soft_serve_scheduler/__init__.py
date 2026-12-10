import pandas as pd

from .algorithms import (sjf_non_preemptive, sjf_preemptive,
                         first_come_first_serve)

from .simulation import Process, into_df, run_simulation

# yapf: disable
PROCESSES: list[Process] = [
    { "arrival": 0, "burst": 20 },
    { "arrival": 5, "burst": 14 },
    { "arrival": 8, "burst": 10 },
    { "arrival": 9, "burst": 8 },
    { "arrival": 10, "burst": 4 },
]
# yapf: enable


def main() -> None:
    fcfs = into_df(run_simulation(PROCESSES, algorithm=first_come_first_serve))
    print("First Come, First Serve:")
    print(fcfs)

    sjf_np = into_df(run_simulation(PROCESSES, algorithm=sjf_non_preemptive))
    print("Shortest Job First (non-preemptive):")
    print(sjf_np)

    sjf_pe = into_df(run_simulation(PROCESSES, algorithm=sjf_preemptive))
    print("Shortest Job First (preemptive):")
    print(sjf_pe)
