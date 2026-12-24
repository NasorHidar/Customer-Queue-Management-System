"""
metrics.py — Metrics computation and Matplotlib chart helpers.

New vs. original:
  - compute_metrics() now includes a Response Time column.
  - plot_gantt() is color-coded, dark/light aware, with centered labels.
  - plot_comparison() is a new bar-chart function for comparison mode.
"""

from typing import Dict, List

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .models import Customer

_COLORS = [
    "#6c63ff",
    "#25d9ff",
    "#ff66c4",
    "#7cf29a",
    "#ffb86b",
    "#a88cff",
    "#60a5fa",
    "#f472b6",
]


# ------------------------------------------------------------------ #
# Metrics DataFrame                                                    #
# ------------------------------------------------------------------ #


def compute_metrics(customers: List[Customer]) -> pd.DataFrame:
    """
    Build a DataFrame of per-customer scheduling metrics.

    Columns: ID, Arrival, Service, Priority, Start, Finish,
             Waiting, Turnaround, Response
    """
    rows = []
    for c in sorted(customers, key=lambda x: x.id):
        if c.start is None:
            raise ValueError(f"Customer C{c.id} has no start time.")
        if c.finish is None:
            raise ValueError(f"Customer C{c.id} has no finish time.")
        start = c.start
        finish = c.finish
        waiting = c.waiting_time
        if waiting is None:
            raise ValueError(f"Customer C{c.id} waiting time could not be computed.")
        turnaround = finish - c.arrival
        response = c.response_time
        if response is None:
            raise ValueError(f"Customer C{c.id} response time could not be computed.")
        rows.append(
            {
                "ID": c.id,
                "Arrival": c.arrival,
                "Service": c.service,
                "Priority": c.priority,
                "Start": start,
                "Finish": finish,
                "Waiting": waiting,
                "Turnaround": turnaround,
                "Response": response,
            }
        )
    return pd.DataFrame(rows)


def compute_averages(df: pd.DataFrame) -> dict:
    """Return dict of average Waiting, Turnaround, and Response times."""
    return {
        "Waiting": df["Waiting"].mean(),
        "Turnaround": df["Turnaround"].mean(),
        "Response": df["Response"].mean(),
    }


# ------------------------------------------------------------------ #
# Gantt Chart                                                          #
# ------------------------------------------------------------------ #


def plot_gantt(
    ax: plt.Axes,
    customers: List[Customer],
    title: str = "Gantt Chart",
    dark: bool = True,
) -> None:
    """
    Draw a horizontal Gantt chart for the given customer list.

    Each customer gets a distinct colour from tab10.
    Labels are centred inside bars when wide enough, outside otherwise.
    """
    ax.clear()

    bg = "#090b18" if dark else "#edf1ff"
    fg = "#f2f5ff" if dark else "#171a33"
    grid_c = "#343b69" if dark else "#bbc2e8"

    ax.set_facecolor(bg)
    ax.figure.set_facecolor(bg)

    sorted_custs = sorted(customers, key=lambda x: x.id)
    y_labels = [f"C{c.id}" for c in sorted_custs]

    for i, c in enumerate(sorted_custs):
        if c.start is None or c.finish is None:
            continue
        color = _COLORS[c.id % len(_COLORS)]
        segments = c.execution_segments or [(c.start, c.finish)]
        for segment_start, segment_finish in segments:
            width = segment_finish - segment_start
            ax.barh(
                i,
                width,
                left=segment_start,
                color=color,
                edgecolor="#f2f5ff",
                linewidth=1.0,
                alpha=0.92,
                height=0.68,
            )
            label = f"{segment_start}→{segment_finish}"
            if width >= 2:
                ax.text(
                    segment_start + width / 2,
                    i,
                    label,
                    ha="center",
                    va="center",
                    fontsize=7,
                    color="white",
                    fontweight="bold",
                )
            else:
                ax.text(
                    segment_finish + 0.1, i, label, ha="left", va="center", fontsize=7, color=fg
                )

    ax.set_yticks(range(len(y_labels)))
    ax.set_yticklabels(y_labels, color=fg, fontsize=9)
    ax.set_xlabel("Time", color=fg, fontsize=9)
    ax.set_title(title, color=fg, fontsize=11, fontweight="bold", pad=10)
    ax.tick_params(colors=fg)
    ax.grid(True, axis="x", linestyle="--", alpha=0.35, color=grid_c)
    for spine in ax.spines.values():
        spine.set_edgecolor(grid_c)


# ------------------------------------------------------------------ #
# Comparison Bar Chart                                                 #
# ------------------------------------------------------------------ #


def plot_comparison(
    ax: plt.Axes,
    results: Dict[str, List[Customer]],
    metric: str = "Waiting",
    dark: bool = True,
) -> None:
    """
    Bar chart comparing average `metric` time across all algorithms.
    `results` is a dict of {algorithm_label: [Customer, ...]}.
    """
    ax.clear()

    bg = "#090b18" if dark else "#edf1ff"
    fg = "#f2f5ff" if dark else "#171a33"
    grid_c = "#343b69" if dark else "#bbc2e8"

    ax.set_facecolor(bg)
    ax.figure.set_facecolor(bg)

    labels = list(results.keys())
    values = [compute_metrics(custs)[metric].mean() for custs in results.values()]
    x = np.arange(len(labels))
    colors = [_COLORS[i % len(_COLORS)] for i in range(len(labels))]

    bars = ax.bar(x, values, color=colors, edgecolor="white", linewidth=0.6, alpha=0.88, width=0.55)

    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.05,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            color=fg,
            fontsize=8,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=18, ha="right", color=fg, fontsize=8)
    ax.set_ylabel(f"Avg {metric} Time", color=fg, fontsize=9)
    ax.set_title(
        f"Algorithm Comparison — Avg {metric} Time",
        color=fg,
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax.tick_params(colors=fg)
    ax.grid(True, axis="y", linestyle="--", alpha=0.35, color=grid_c)
    for spine in ax.spines.values():
        spine.set_edgecolor(grid_c)
