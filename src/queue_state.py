"""In-memory customer queue state independent of Tkinter."""

from typing import Iterable, List

from .models import Customer


class CustomerQueueState:
    def __init__(self) -> None:
        self.customers: List[Customer] = []
        self.next_id = 1

    def list_customers(self) -> List[Customer]:
        return list(self.customers)

    def add(self, arrival: int, service: int, priority: int) -> Customer:
        if type(arrival) is not int or arrival < 0:
            raise ValueError("Arrival time must be a non-negative integer.")
        if type(service) is not int or service < 1:
            raise ValueError("Service time must be an integer greater than or equal to 1.")
        if type(priority) is not int:
            raise ValueError("Priority must be an integer.")

        customer = Customer(
            id=self.next_id,
            arrival=arrival,
            service=service,
            priority=priority,
        )
        self.customers.append(customer)
        self.next_id += 1
        return customer

    def import_rows(self, rows: Iterable[tuple[int, int, int]]) -> int:
        validated = list(rows)
        for arrival, service, priority in validated:
            if type(arrival) is not int or arrival < 0:
                raise ValueError("Arrival time must be a non-negative integer.")
            if type(service) is not int or service < 1:
                raise ValueError("Service time must be an integer greater than or equal to 1.")
            if type(priority) is not int:
                raise ValueError("Priority must be an integer.")

        for arrival, service, priority in validated:
            self.add(arrival, service, priority)
        return len(validated)

    def remove(self, customer_ids: Iterable[int]) -> int:
        ids = set(customer_ids)
        before = len(self.customers)
        kept = [customer for customer in self.customers if customer.id not in ids]
        self.customers[:] = kept
        return before - len(self.customers)

    def clear(self) -> None:
        self.customers[:] = []
        self.next_id = 1
