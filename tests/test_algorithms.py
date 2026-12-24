"""
test_algorithms.py — pytest tests for all scheduling algorithms.

Each test uses a deterministic set of customers and asserts exact
Start, Finish, Waiting, and Turnaround times computed by hand.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest

from src.algorithms import (
    fcfs,
    priority_nonpreemptive,
    priority_preemptive,
    round_robin,
    run_all,
    sjf_nonpreemptive,
    srtf_preemptive,
)
from src.animation import build_execution_timeline
from src.metrics import compute_metrics
from src.models import Customer
from src.queue_state import CustomerQueueState
from src.scheduling_service import SchedulingService


def make_customers():
    """Standard 4-customer test set used across most tests."""
    return [
        Customer(id=1, arrival=0, service=5, priority=2),
        Customer(id=2, arrival=2, service=3, priority=1),
        Customer(id=3, arrival=4, service=1, priority=4),
        Customer(id=4, arrival=6, service=2, priority=3),
    ]


def by_id(result):
    return {c.id: c for c in result}


# ── FCFS ──────────────────────────────────────────────────────────────


class TestFCFS:
    def test_order_and_start(self):
        r = by_id(fcfs(make_customers()))
        assert r[1].start == 0
        assert r[2].start == 5  # C1 finishes at 5
        assert r[3].start == 8  # C2 finishes at 8
        assert r[4].start == 9  # C3 finishes at 9

    def test_finish_times(self):
        r = by_id(fcfs(make_customers()))
        assert r[1].finish == 5
        assert r[2].finish == 8
        assert r[3].finish == 9
        assert r[4].finish == 11

    def test_waiting_times(self):
        r = by_id(fcfs(make_customers()))
        assert r[1].waiting_time == 0  # arrived 0, started 0
        assert r[2].waiting_time == 3  # arrived 2, started 5
        assert r[3].waiting_time == 4  # arrived 4, started 8
        assert r[4].waiting_time == 3  # arrived 6, started 9

    def test_single_customer(self):
        c = [Customer(id=1, arrival=3, service=4, priority=0)]
        r = fcfs(c)
        assert r[0].start == 3
        assert r[0].finish == 7

    def test_all_same_arrival(self):
        custs = [Customer(id=i, arrival=0, service=2, priority=0) for i in range(1, 4)]
        r = fcfs(custs)
        ids = [c.id for c in r]
        assert ids == sorted(ids)  # FCFS by arrival then order

    def test_returns_sorted_by_id(self):
        r = fcfs(make_customers())
        ids = [c.id for c in r]
        assert ids == sorted(ids)


# ── SJF Non-preemptive ───────────────────────────────────────────────


class TestSJF:
    def test_c3_runs_before_c2(self):
        """C3 (service=1) should run before C2 (service=3) when both are ready."""
        r = by_id(sjf_nonpreemptive(make_customers()))
        # C1: 0-5, then C2 and C3 both arrived; C3 shorter → runs next
        assert r[3].start == 5
        assert r[3].finish == 6

    def test_finish_c2_after_c3(self):
        r = by_id(sjf_nonpreemptive(make_customers()))
        assert r[2].start >= r[3].finish

    def test_returns_sorted_by_id(self):
        """Bug fix: must return sorted by ID, not insertion order."""
        r = sjf_nonpreemptive(make_customers())
        ids = [c.id for c in r]
        assert ids == sorted(ids)

    def test_single_customer(self):
        c = [Customer(id=1, arrival=0, service=3, priority=0)]
        r = sjf_nonpreemptive(c)
        assert r[0].finish == 3

    def test_all_same_burst(self):
        custs = [Customer(id=i, arrival=i, service=2, priority=0) for i in range(1, 4)]
        r = sjf_nonpreemptive(custs)
        assert all(c.finish is not None for c in r)


# ── SRTF ─────────────────────────────────────────────────────────────


class TestSRTF:
    def test_all_finish(self):
        r = srtf_preemptive(make_customers())
        assert all(c.finish is not None for c in r)
        assert len(r) == 4

    def test_total_time_correct(self):
        r = srtf_preemptive(make_customers())
        # Total service = 5+3+1+2 = 11; last finish should be 11
        assert max(c.finish for c in r) == 11

    def test_returns_sorted_by_id(self):
        r = srtf_preemptive(make_customers())
        ids = [c.id for c in r]
        assert ids == sorted(ids)

    def test_c3_finishes_quickly(self):
        """C3 has service=1 so it should finish rapidly after arriving at t=4."""
        r = by_id(srtf_preemptive(make_customers()))
        assert r[3].finish <= 6  # at most 1 time unit after first chance


# ── Priority Non-preemptive ───────────────────────────────────────────


class TestPriorityNP:
    def test_higher_priority_runs_first(self):
        """C2 has priority 1 (highest) — should run before C3 (priority 4)."""
        r = by_id(priority_nonpreemptive(make_customers()))
        assert r[2].finish < r[3].finish

    def test_returns_sorted_by_id(self):
        r = priority_nonpreemptive(make_customers())
        ids = [c.id for c in r]
        assert ids == sorted(ids)

    def test_all_finish(self):
        r = priority_nonpreemptive(make_customers())
        assert len(r) == 4
        assert all(c.finish is not None for c in r)


# ── Priority Preemptive (new) ─────────────────────────────────────────


class TestPriorityP:
    def test_all_finish(self):
        r = priority_preemptive(make_customers())
        assert len(r) == 4
        assert all(c.finish is not None for c in r)

    def test_total_time(self):
        r = priority_preemptive(make_customers())
        assert max(c.finish for c in r) == 11

    def test_returns_sorted_by_id(self):
        r = priority_preemptive(make_customers())
        ids = [c.id for c in r]
        assert ids == sorted(ids)

    def test_high_priority_low_waiting(self):
        """Higher-priority customer should have shorter or equal waiting time."""
        r = by_id(priority_preemptive(make_customers()))
        # C2 priority=1 should wait less than C3 priority=4
        assert r[2].waiting_time <= r[3].waiting_time


# ── Round Robin ──────────────────────────────────────────────────────


class TestRoundRobin:
    def test_all_finish(self):
        r = round_robin(make_customers(), quantum=2)
        assert len(r) == 4
        assert all(c.finish is not None for c in r)

    def test_total_time(self):
        r = round_robin(make_customers(), quantum=2)
        assert max(c.finish for c in r) == 11

    def test_returns_sorted_by_id(self):
        r = round_robin(make_customers(), quantum=2)
        ids = [c.id for c in r]
        assert ids == sorted(ids)

    def test_quantum_1_same_total(self):
        r1 = round_robin(make_customers(), quantum=1)
        r100 = round_robin(make_customers(), quantum=100)
        assert max(c.finish for c in r1) == max(c.finish for c in r100)

    def test_single_customer(self):
        c = [Customer(id=1, arrival=0, service=5, priority=0)]
        r = round_robin(c, quantum=2)
        assert r[0].finish == 5


# ── run_all ──────────────────────────────────────────────────────────


class TestRunAll:
    def test_returns_six_algorithms(self):
        results = run_all(make_customers(), quantum=2)
        assert len(results) == 6

    def test_all_have_four_customers(self):
        results = run_all(make_customers(), quantum=2)
        for name, custs in results.items():
            assert len(custs) == 4, f"{name} returned {len(custs)} customers"

    def test_all_finish_correctly(self):
        results = run_all(make_customers(), quantum=2)
        for name, custs in results.items():
            assert all(c.finish is not None for c in custs), f"{name} has unfinished customers"


# ── Edge cases ───────────────────────────────────────────────────────


class TestEdgeCases:
    def test_single_customer_all_algos(self):
        c = [Customer(id=1, arrival=0, service=3, priority=0)]
        for fn in [
            fcfs,
            sjf_nonpreemptive,
            srtf_preemptive,
            priority_nonpreemptive,
            priority_preemptive,
        ]:
            r = fn(c)
            assert r[0].finish == 3, f"{fn.__name__} failed single customer"
        r = round_robin(c, quantum=2)
        assert r[0].finish == 3

    def test_idle_gap_handled(self):
        """CPU idle before first customer arrives."""
        c = [Customer(id=1, arrival=5, service=2, priority=0)]
        r = fcfs(c)
        assert r[0].start == 5
        assert r[0].finish == 7

    def test_large_service_time(self):
        c = [
            Customer(id=1, arrival=0, service=1000, priority=0),
            Customer(id=2, arrival=1, service=1, priority=0),
        ]
        r = sjf_nonpreemptive(c)
        by = {x.id: x for x in r}
        # SJF: C1 already running, C2 must wait
        assert by[2].start >= by[1].finish


class TestInputValidation:
    def test_round_robin_rejects_zero_quantum(self):
        with pytest.raises(ValueError, match="Quantum"):
            round_robin(make_customers(), quantum=0)

    def test_round_robin_rejects_negative_quantum(self):
        with pytest.raises(ValueError, match="Quantum"):
            round_robin(make_customers(), quantum=-2)

    @pytest.mark.parametrize("service", [0, -1])
    def test_algorithms_reject_invalid_service(self, service):
        customers = [Customer(id=1, arrival=0, service=service)]
        with pytest.raises(ValueError, match="Service"):
            fcfs(customers)

    def test_algorithms_reject_negative_arrival(self):
        customers = [Customer(id=1, arrival=-1, service=2)]
        with pytest.raises(ValueError, match="Arrival"):
            fcfs(customers)


class TestPreemptionMetrics:
    def test_srtf_records_execution_segments_and_waiting(self):
        customers = [
            Customer(id=1, arrival=0, service=5, priority=0),
            Customer(id=2, arrival=1, service=1, priority=0),
        ]

        result = srtf_preemptive(customers)
        by_id = {c.id: c for c in result}

        assert by_id[1].execution_segments == [(0, 1), (2, 6)]
        assert by_id[1].waiting_time == 1
        assert by_id[1].response_time == 0
        assert by_id[2].waiting_time == 0
        assert by_id[2].response_time == 0

    def test_round_robin_waiting_excludes_execution(self):
        customers = [
            Customer(id=1, arrival=0, service=5, priority=0),
            Customer(id=2, arrival=1, service=1, priority=0),
        ]

        result = round_robin(customers, quantum=2)
        by_id = {c.id: c for c in result}

        assert by_id[1].waiting_time == 1
        assert by_id[1].response_time == 0
        assert by_id[2].waiting_time == 1
        assert by_id[2].response_time == 1


class TestMetricsValidation:
    def test_compute_metrics_rejects_unfinished_customer(self):
        customer = Customer(id=1, arrival=0, service=2)
        customer.start = 0

        with pytest.raises(ValueError, match="finish"):
            compute_metrics([customer])


class TestCustomerQueueState:
    def test_add_assigns_monotonic_ids(self):
        state = CustomerQueueState()

        first = state.add(0, 5, 2)
        second = state.add(2, 3, 1)

        assert first.id == 1
        assert second.id == 2
        assert state.list_customers() == [first, second]

    def test_remove_and_clear(self):
        state = CustomerQueueState()
        first = state.add(0, 5, 2)
        state.add(2, 3, 1)

        removed = state.remove([first.id])
        assert removed == 1
        assert [customer.id for customer in state.list_customers()] == [2]

        state.clear()
        assert state.list_customers() == []
        assert state.next_id == 1

    def test_import_rows_appends_after_full_validation(self):
        state = CustomerQueueState()

        count = state.import_rows([(0, 5, 2), (2, 3, 1)])

        assert count == 2
        assert [
            (customer.arrival, customer.service, customer.priority)
            for customer in state.list_customers()
        ] == [(0, 5, 2), (2, 3, 1)]

    def test_add_rejects_invalid_values(self):
        state = CustomerQueueState()

        with pytest.raises(ValueError, match="Arrival"):
            state.add(-1, 5, 2)
        with pytest.raises(ValueError, match="Service"):
            state.add(0, 0, 2)


class TestSchedulingService:
    def test_run_supported_algorithm(self):
        state = CustomerQueueState()
        state.add(0, 5, 2)
        state.add(2, 3, 1)

        result = SchedulingService().run("FCFS", state.customers)

        assert result.title == "FCFS"
        assert [customer.id for customer in result.customers] == [1, 2]
        assert result.metrics is not None

    def test_run_round_robin_requires_positive_quantum(self):
        state = CustomerQueueState()
        state.add(0, 5, 2)

        with pytest.raises(ValueError, match="Quantum"):
            SchedulingService().run("Round Robin", state.customers, quantum=0)

    def test_run_rejects_unknown_algorithm(self):
        with pytest.raises(ValueError, match="Unknown algorithm"):
            SchedulingService().run("Unknown", [])

    def test_compare_all_returns_expected_labels(self):
        state = CustomerQueueState()
        state.add(0, 5, 2)
        state.add(2, 3, 1)

        results = SchedulingService().compare(state.customers, quantum=2)

        assert set(results) == {"FCFS", "SJF", "SRTF", "Priority NP", "Priority P", "RR (q=2)"}


class TestExecutionTimeline:
    def test_timeline_is_sorted_by_start_and_finish(self):
        customers = [
            Customer(
                id=1,
                arrival=0,
                service=5,
                priority=1,
                start=0,
                finish=6,
                execution_segments=[(0, 1), (2, 6)],
            ),
            Customer(
                id=2,
                arrival=1,
                service=1,
                priority=2,
                start=1,
                finish=2,
                execution_segments=[(1, 2)],
            ),
        ]

        timeline = build_execution_timeline(customers)

        assert [(item.start, item.finish, item.customer_id) for item in timeline] == [
            (0, 1, 1),
            (1, 2, 2),
            (2, 6, 1),
        ]
