"""
models.py — Customer dataclass with computed metric properties.
"""
from dataclasses import dataclass
from typing import Optional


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

    def __post_init__(self) -> None:
        self.remaining = self.service

    # ------------------------------------------------------------------ #
    # Computed scheduling metrics                                          #
    # ------------------------------------------------------------------ #

    @property
    def waiting_time(self) -> Optional[int]:
        """Time spent waiting before first execution begins."""
        if self.start is None:
            return None
        return self.start - self.arrival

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
