from collections import deque

from soft_serve_scheduler.simulation import (Process, ALGORITHM_STEP_DONE,
                                             ALGORITHM_STEP_NEXT_PROCESS,
                                             ALGORITHM_STEP_TICK)


# state: { current_process: uint, queue: deque }
def first_come_first_serve(current_time: int, state: dict,
                           processes: list[Process]) -> int:
    """Implementation of First Come, First Serve algorithm"""
    # print(f"[{current_time}] fcfs loop iteration started")
    if len(state) == 0:
        state["current_process"] = -1
        state["queue"] = deque()

    # gather any processes that are within the current time
    push = [(idx, process) for idx, process in enumerate(processes)
            if process["arrival"] == current_time and process["burst"] >= 0]

    # if there's nothing to push to the queue, pop from the queue and to do, we can terminate the loop
    if len(push) == 0 and len(
            state["queue"]) == 0 and state["current_process"] == -1:
        # print(f"[{current_time}] got done nothing to push nor run, algorithm terminated")
        return ALGORITHM_STEP_DONE

    # push it to the queue
    if len(push) > 0:
        # TODO: handle duplicated arrival times
        # there should no processes arrive at the same time (as of now)
        assert len(push) == 1

        #print(f"[{current_time}] pushed process {push[0]} to the queue")
        state["queue"].append(push[0])

    # run if we have nothing to do.
    if state["current_process"] == -1:
        idx, process = state["queue"].popleft()
        #print(f"[{current_time}] pop'ed process {idx} out of the queue")
        state["current_process"] = idx
    else:
        idx = state["current_process"]
        process = processes[idx]

        # we like to keep the original value of `burst` field, `_burst` is
        # for calculation purposes.
        process["_burst"] = process["burst"]

    # fun stuff begins!
    if process["_burst"] > 0:
        process["_burst"] = process["_burst"] - 1
        # print(f"[{current_time}] process {idx} not done")
        return ALGORITHM_STEP_TICK

    # stop the current process and pop pending processes immediately
    process["completion"] = current_time
    process["turn_around"] = current_time - process["arrival"]
    process["waiting"] = process["burst"]
    state["current_process"] = -1

    # print(f"[{current_time}] process {idx} done")
    return ALGORITHM_STEP_NEXT_PROCESS
