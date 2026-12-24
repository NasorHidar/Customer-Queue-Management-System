"""Chronological timeline helpers for Gantt animation."""
from dataclasses import dataclass
from typing import Iterable, List

from .models import Customer


@dataclass(frozen=True)
class ExecutionSlice:
    customer_id: int
    start: int
    finish: int


def build_execution_timeline(customers: Iterable[Customer]) -> List[ExecutionSlice]:
    timeline: List[ExecutionSlice] = []
    for customer in customers:
        segments = customer.execution_segments
        if not segments and customer.start is not None and customer.finish is not None:
            segments = [(customer.start, customer.finish)]
        for start, finish in segments:
            timeline.append(
                ExecutionSlice(
                    customer_id=customer.id,
                    start=start,
                    finish=finish,
                )
            )
    return sorted(
        timeline,
        key=lambda item: (item.start, item.finish, item.customer_id),
    )
