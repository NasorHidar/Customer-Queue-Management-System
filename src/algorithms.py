"""
algorithms.py — All scheduling algorithms for the queue simulator.

Bug fixes vs. original:
  - SJF: was returning unsorted `finished`; now returns sorted by ID.
  - Input validation delegated to GUI; algorithms assume valid inputs.

New additions:
  - priority_preemptive()
  - run_all() convenience wrapper
"""
import copy
from typing import Dict, List

from .models import Customer


# ------------------------------------------------------------------ #
# FCFS                                                                 #
# ------------------------------------------------------------------ #

def fcfs(customers: List[Customer]) -> List[Customer]:
    """First Come First Serve: processes in strict arrival order."""
    time = 0
    order = sorted(copy.deepcopy(customers), key=lambda c: c.arrival)
    for c in order:
        if time < c.arrival:
            time = c.arrival
        c.start = time
        time += c.service
        c.finish = time
    return sorted(order, key=lambda x: x.id)


# ------------------------------------------------------------------ #
# SJF — Non-preemptive                                                 #
# ------------------------------------------------------------------ #

def sjf_nonpreemptive(customers: List[Customer]) -> List[Customer]:
    """Shortest Job First (non-preemptive): pick shortest burst among ready."""
    time = 0
    remaining = sorted(copy.deepcopy(customers), key=lambda x: x.arrival)
    finished: List[Customer] = []

    while remaining:
        arrived = [c for c in remaining if c.arrival <= time]
        if not arrived:
            time = remaining[0].arrival
            arrived = [c for c in remaining if c.arrival <= time]
        next_c = min(arrived, key=lambda x: x.service)
        next_c.start = time
        time += next_c.service
        next_c.finish = time
        finished.append(next_c)
        remaining.remove(next_c)

    # BUG FIX: original discarded the sorted result; return sorted by ID
    return sorted(finished, key=lambda x: x.id)


# ------------------------------------------------------------------ #
# SRTF — Preemptive                                                    #
# ------------------------------------------------------------------ #

def srtf_preemptive(customers: List[Customer]) -> List[Customer]:
    """Shortest Remaining Time First: preempt when a shorter job arrives."""
    time = 0
    remaining = sorted(copy.deepcopy(customers), key=lambda x: x.arrival)
    ready: List[Customer] = []
    finished: List[Customer] = []

    while remaining or ready:
        while remaining and remaining[0].arrival <= time:
            ready.append(remaining.pop(0))
        if not ready:
            time = remaining[0].arrival
            continue
        curr = min(ready, key=lambda x: x.remaining)
        if curr.start is None:
            curr.start = time
        curr.remaining -= 1
        time += 1
        while remaining and remaining[0].arrival <= time:
            ready.append(remaining.pop(0))
        if curr.remaining == 0:
            curr.finish = time
            finished.append(curr)
            ready.remove(curr)

    return sorted(finished, key=lambda x: x.id)


# ------------------------------------------------------------------ #
# Priority — Non-preemptive                                            #
# ------------------------------------------------------------------ #

def priority_nonpreemptive(customers: List[Customer]) -> List[Customer]:
    """Priority scheduling (non-preemptive). Lower value = higher priority."""
    time = 0
    remaining = sorted(copy.deepcopy(customers), key=lambda x: x.arrival)
    finished: List[Customer] = []

    while remaining:
        arrived = [c for c in remaining if c.arrival <= time]
        if not arrived:
            time = remaining[0].arrival
            arrived = [c for c in remaining if c.arrival <= time]
        # Tie-break by arrival time to ensure determinism
        next_c = min(arrived, key=lambda x: (x.priority, x.arrival))
        next_c.start = time
        time += next_c.service
        next_c.finish = time
        finished.append(next_c)
        remaining.remove(next_c)

    return sorted(finished, key=lambda x: x.id)


# ------------------------------------------------------------------ #
# Priority — Preemptive (NEW)                                          #
# ------------------------------------------------------------------ #

def priority_preemptive(customers: List[Customer]) -> List[Customer]:
    """Priority scheduling (preemptive). Preempts when a higher-priority job arrives."""
    time = 0
    remaining = sorted(copy.deepcopy(customers), key=lambda x: x.arrival)
    ready: List[Customer] = []
    finished: List[Customer] = []

    while remaining or ready:
        while remaining and remaining[0].arrival <= time:
            ready.append(remaining.pop(0))
        if not ready:
            time = remaining[0].arrival
            continue
        curr = min(ready, key=lambda x: (x.priority, x.arrival))
        if curr.start is None:
            curr.start = time
        curr.remaining -= 1
        time += 1
        while remaining and remaining[0].arrival <= time:
            ready.append(remaining.pop(0))
        if curr.remaining == 0:
            curr.finish = time
            finished.append(curr)
            ready.remove(curr)

    return sorted(finished, key=lambda x: x.id)


# ------------------------------------------------------------------ #
# Round Robin                                                          #
# ------------------------------------------------------------------ #

def round_robin(customers: List[Customer], quantum: int) -> List[Customer]:
    """Round Robin with configurable time quantum."""
    time = 0
    remaining = sorted(copy.deepcopy(customers), key=lambda x: x.arrival)
    queue: List[Customer] = []
    finished: List[Customer] = []

    while remaining or queue:
        while remaining and remaining[0].arrival <= time:
            queue.append(remaining.pop(0))
        if not queue:
            time = remaining[0].arrival
            continue
        c = queue.pop(0)
        if c.start is None:
            c.start = time
        run = min(quantum, c.remaining)
        c.remaining -= run
        time += run
        while remaining and remaining[0].arrival <= time:
            queue.append(remaining.pop(0))
        if c.remaining == 0:
            c.finish = time
            finished.append(c)
        else:
            queue.append(c)

    return sorted(finished, key=lambda x: x.id)


# ------------------------------------------------------------------ #
# Comparison helper                                                    #
# ------------------------------------------------------------------ #

def run_all(customers: List[Customer], quantum: int = 2) -> Dict[str, List[Customer]]:
    """Run every algorithm and return a mapping of label → result list."""
    return {
        "FCFS":            fcfs(customers),
        "SJF":             sjf_nonpreemptive(customers),
        "SRTF":            srtf_preemptive(customers),
        "Priority NP":     priority_nonpreemptive(customers),
        "Priority P":      priority_preemptive(customers),
        f"RR (q={quantum})": round_robin(customers, quantum),
    }
