"""
models.py — Customer dataclass with computed metric properties.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple


@dataclass
class Customer:
    """Represents a single customer (or process) in the scheduling simulation."""

    id: int
    arrival: int
    service: int
    priority: int = 0
    start: Optional[int] = None
    finish: Optional[int] = None
    remaining: Optional[int] = None
    execution_segments: List[Tuple[int, int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.remaining = self.service

    def reset_scheduling_state(self) -> None:
        """Reset mutable simulation fields before a fresh scheduling run."""
        self.start = None
        self.finish = None
        self.remaining = self.service
        self.execution_segments = []

    # ------------------------------------------------------------------ #
    # Computed scheduling metrics                                          #
    # ------------------------------------------------------------------ #

    @property
    def waiting_time(self) -> Optional[int]:
        """Total time spent waiting while the customer was not executing."""
        if self.finish is None:
            return None
        return max(0, self.finish - self.arrival - self.service)

    @property
    def turnaround_time(self) -> Optional[int]:
        """Total time from arrival to completion."""
        if self.finish is None:
            return None
        return self.finish - self.arrival

    @property
    def response_time(self) -> Optional[int]:
        """Time from arrival until the customer first receives service."""
        if self.start is None:
            return None
        return self.start - self.arrival
