from soft_serve_scheduler.simulation import (Process, ALGORITHM_STEP_DONE,
                                             ALGORITHM_STEP_NEXT_PROCESS,
                                             ALGORITHM_STEP_TICK)


def sjf_preemptive(current_time: int, state: dict,
                   processes: list[Process]) -> int:
    """Implementation of Shortest Job First (preemptive)"""
    return _sjf_inner(current_time, state, processes, True)


def sjf_non_preemptive(current_time: int, state: dict,
                       processes: list[Process]) -> int:
    """Implementation of Shortest Job First (non-preemptive)"""
    return _sjf_inner(current_time, state, processes, False)


def _sjf_inner(current_time: int, state: dict, processes: list[Process],
               greedy: bool) -> int:
    """
    Common implementation of Shortest Job First where it requires additional
    `greedy`, whether to switch to the next process if it is added when a process
    is being added or there with its burst time is shorter than the current one.
    """
    # print(f"[{current_time}] sjf loop iteration started (greedy={greedy})")
    state.setdefault("current_process", -1)
    idx = state["current_process"]

    # pick a job when the CPU is free (or on every tick when greedy/preemptive)
    if idx == -1 or greedy:
        # ready = arrived and not finished (the running process included)
        ready = [
            i for i, p in enumerate(processes)
            if p["arrival"] <= current_time and "completion" not in p
        ]

        if len(ready) == 0:
            if all("completion" in p for p in processes):
                # print(
                #     f"[{current_time}] all processes done, algorithm terminated"
                # )
                return ALGORITHM_STEP_DONE

            # CPU is idle until the next process arrives
            # print(f"[{current_time}] nothing arrived yet, CPU idle")
            return ALGORITHM_STEP_TICK

        # pick the shortest remaining time. when tied, it will choose who goes first
        # (`_burst` only exists once a process has started running)
        idx = min(ready,
                  key=lambda i: (processes[i].get("_burst", processes[i]["burst"]),
                                 processes[i]["arrival"]))

        # if idx != state["current_process"]:
        #     print(f"[{current_time}] switched to process {idx} "
        #           f"(burst left={processes[idx]['burst']}, ready={ready})")

        state["current_process"] = idx

    process = processes[idx]

    if not "_burst" in process:
        # we like to keep the original value of `burst` field,
        # `_burst` is for calculation purposes.
        process["_burst"] = process["burst"]

    if process["_burst"] > 0:
        process["_burst"] -= 1
        # print(f"[{current_time}] process {idx} not done "
        #       f"(burst left={process['burst']})")
        return ALGORITHM_STEP_TICK

    process["completion"] = current_time
    process["turn_around"] = current_time - process["arrival"]
    process["waiting"] = process["turn_around"] - process["burst"]
    state["current_process"] = -1

    # print(f"[{current_time}] process {idx} done")
    return ALGORITHM_STEP_NEXT_PROCESS
