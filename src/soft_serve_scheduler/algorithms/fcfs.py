from collections import deque

from ..simulation import (Process, ALGORITHM_STEP_DONE,
                          ALGORITHM_STEP_NEXT_PROCESS, ALGORITHM_STEP_TICK)


# state: { current_process: uint, queue: deque, pushed_at: int }
def first_come_first_serve(current_time: int, state: dict,
                           processes: list[Process]) -> int:
    """Implementation of First Come, First Serve algorithm"""
    # print(f"[{current_time}] fcfs loop iteration started")
    if len(state) == 0:
        state["current_process"] = -1
        state["queue"] = deque()
        state["pushed_at"] = -1

    # gather any processes that are within the current time. after a process
    # finishes we get called again at the same time, and those arrivals are
    # already queued, so only gather them on the first call for each time.
    push = []
    if state["pushed_at"] != current_time:
        state["pushed_at"] = current_time
        push = [(idx, process) for idx, process in enumerate(processes)
                if process["arrival"] == current_time and process["burst"] >= 0]

    # push them to the queue. processes arriving at the same time are
    # queued in list order, so the lower-numbered process goes first.
    if len(push) > 0:
        #print(f"[{current_time}] pushed processes {push} to the queue")
        state["queue"].extend(push)

    # nothing to run: either every process is done, or the CPU sits idle
    # until the next one arrives
    if len(state["queue"]) == 0 and state["current_process"] == -1:
        if all("completion" in process for process in processes):
            # print(f"[{current_time}] all processes done, algorithm terminated")
            return ALGORITHM_STEP_DONE

        # print(f"[{current_time}] nothing arrived yet, CPU idle")
        return ALGORITHM_STEP_TICK

    # run if we have nothing to do.
    if state["current_process"] == -1:
        idx, process = state["queue"].popleft()
        #print(f"[{current_time}] pop'ed process {idx} out of the queue")
        state["current_process"] = idx

        # we like to keep the original value of `burst` field, `_burst` is
        # for calculation purposes.
        process["_burst"] = process["burst"]
    else:
        idx = state["current_process"]
        process = processes[idx]

    # fun stuff begins!
    if process["_burst"] > 0:
        process["_burst"] = process["_burst"] - 1
        # print(f"[{current_time}] process {idx} not done")
        return ALGORITHM_STEP_TICK

    # stop the current process and pop pending processes immediately
    process["completion"] = current_time
    process["turn_around"] = current_time - process["arrival"]
    process["waiting"] = process["turn_around"] - process["burst"]
    state["current_process"] = -1

    # print(f"[{current_time}] process {idx} done")
    return ALGORITHM_STEP_NEXT_PROCESS
