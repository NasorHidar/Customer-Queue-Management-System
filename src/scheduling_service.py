"""Application-level scheduling dispatch and metrics coordination."""

from dataclasses import dataclass
from typing import Dict, List

import pandas as pd

from .algorithms import (
    fcfs,
    priority_nonpreemptive,
    priority_preemptive,
    round_robin,
    run_all,
    sjf_nonpreemptive,
    srtf_preemptive,
)
from .metrics import compute_metrics
from .models import Customer


@dataclass
class SimulationResult:
    title: str
    customers: List[Customer]
    metrics: pd.DataFrame


class SchedulingService:
    def run(
        self,
        algorithm: str,
        customers: List[Customer],
        quantum: int = 2,
    ) -> SimulationResult:
        if algorithm == "FCFS":
            title = "FCFS"
            result = fcfs(customers)
        elif algorithm == "SJF":
            title = "SJF - Non-preemptive"
            result = sjf_nonpreemptive(customers)
        elif algorithm == "SRTF":
            title = "SRTF - Preemptive"
            result = srtf_preemptive(customers)
        elif algorithm == "Priority NP":
            title = "Priority - Non-preemptive"
            result = priority_nonpreemptive(customers)
        elif algorithm == "Priority P":
            title = "Priority - Preemptive"
            result = priority_preemptive(customers)
        elif algorithm == "Round Robin":
            if type(quantum) is not int or quantum < 1:
                raise ValueError("Quantum must be an integer greater than or equal to 1.")
            title = f"Round Robin (q={quantum})"
            result = round_robin(customers, quantum)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

        return SimulationResult(
            title=title,
            customers=result,
            metrics=compute_metrics(result),
        )

    def compare(
        self,
        customers: List[Customer],
        quantum: int = 2,
    ) -> Dict[str, List[Customer]]:
        if type(quantum) is not int or quantum < 1:
            raise ValueError("Quantum must be an integer greater than or equal to 1.")
        return run_all(customers, quantum=quantum)
