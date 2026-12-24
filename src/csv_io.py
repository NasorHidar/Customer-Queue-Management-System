"""Strict, atomic CSV parsing for customer queue imports."""

import csv
import re
from pathlib import Path
from typing import List, Tuple, Union

_INTEGER_PATTERN = re.compile(r"[+-]?\d+\Z")


def _parse_integer(value: str, field: str, row_number: int) -> int:
    text = value.strip()
    if not _INTEGER_PATTERN.fullmatch(text):
        raise ValueError(f"{field} must be an integer on CSV row {row_number}; got {value!r}.")
    return int(text)


def parse_customer_csv(path: Union[str, Path]) -> List[Tuple[int, int, int]]:
    """Parse and validate the complete CSV before returning any rows."""
    parsed: List[Tuple[int, int, int]] = []

    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        try:
            headers = next(reader)
        except StopIteration:
            raise ValueError("CSV file is empty.")

        normalized = [header.strip().lower() for header in headers]
        required = ("arrival", "service", "priority")
        missing = [name.capitalize() for name in required if name not in normalized]
        if missing:
            raise ValueError("CSV is missing required header(s): " + ", ".join(missing) + ".")

        indexes = {name: normalized.index(name) for name in required}
        for row_number, row in enumerate(reader, start=2):
            if not row or all(not value.strip() for value in row):
                continue

            max_index = max(indexes.values())
            if len(row) <= max_index:
                raise ValueError(
                    f"CSV row {row_number} does not contain Arrival, Service, and Priority."
                )

            arrival = _parse_integer(row[indexes["arrival"]], "Arrival", row_number)
            service = _parse_integer(row[indexes["service"]], "Service", row_number)
            priority = _parse_integer(row[indexes["priority"]], "Priority", row_number)

            if arrival < 0:
                raise ValueError(
                    f"Arrival must be non-negative on CSV row {row_number}; got {arrival}."
                )
            if service < 1:
                raise ValueError(
                    f"Service must be at least 1 on CSV row {row_number}; got {service}."
                )

            parsed.append((arrival, service, priority))

    return parsed
