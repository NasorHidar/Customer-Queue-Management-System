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

# Color palette (tab10 is perceptually distinct)
_COLORS = list(plt.cm.tab10.colors)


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
        start = c.start if c.start is not None else 0
        finish = c.finish if c.finish is not None else start
        waiting = start - c.arrival
        turnaround = finish - c.arrival
        response = start - c.arrival          # = waiting for non-preemptive algos
        rows.append({
            "ID":         c.id,
            "Arrival":    c.arrival,
            "Service":    c.service,
            "Priority":   c.priority,
            "Start":      start,
            "Finish":     finish,
            "Waiting":    waiting,
            "Turnaround": turnaround,
            "Response":   response,
        })
    return pd.DataFrame(rows)


def compute_averages(df: pd.DataFrame) -> dict:
    """Return dict of average Waiting, Turnaround, and Response times."""
    return {
        "Waiting":    df["Waiting"].mean(),
        "Turnaround": df["Turnaround"].mean(),
        "Response":   df["Response"].mean(),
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

    bg = "#1e1e2e" if dark else "#f5f5f7"
    fg = "#cdd6f4" if dark else "#1c1c1e"
    grid_c = "#45475a" if dark else "#d0d0d8"

    ax.set_facecolor(bg)
    ax.figure.set_facecolor(bg)

    sorted_custs = sorted(customers, key=lambda x: x.id)
    y_labels = [f"C{c.id}" for c in sorted_custs]

    for i, c in enumerate(sorted_custs):
        if c.start is None or c.finish is None:
            continue
        color = _COLORS[c.id % len(_COLORS)]
        width = c.finish - c.start
        ax.barh(i, width, left=c.start, color=color,
                edgecolor="white", linewidth=0.6, alpha=0.88, height=0.6)
        label = f"{c.start}→{c.finish}"
        if width >= 2:
            ax.text(c.start + width / 2, i, label,
                    ha="center", va="center", fontsize=7,
                    color="white", fontweight="bold")
        else:
            ax.text(c.finish + 0.1, i, label,
                    ha="left", va="center", fontsize=7, color=fg)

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

    bg = "#1e1e2e" if dark else "#f5f5f7"
    fg = "#cdd6f4" if dark else "#1c1c1e"
    grid_c = "#45475a" if dark else "#d0d0d8"

    ax.set_facecolor(bg)
    ax.figure.set_facecolor(bg)

    labels = list(results.keys())
    values = [compute_metrics(custs)[metric].mean() for custs in results.values()]
    x = np.arange(len(labels))
    colors = [_COLORS[i % len(_COLORS)] for i in range(len(labels))]

    bars = ax.bar(x, values, color=colors, edgecolor="white",
                  linewidth=0.6, alpha=0.88, width=0.55)

    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.05,
            f"{val:.2f}",
            ha="center", va="bottom", color=fg, fontsize=8,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=18, ha="right", color=fg, fontsize=8)
    ax.set_ylabel(f"Avg {metric} Time", color=fg, fontsize=9)
    ax.set_title(f"Algorithm Comparison — Avg {metric} Time",
                 color=fg, fontsize=11, fontweight="bold", pad=10)
    ax.tick_params(colors=fg)
    ax.grid(True, axis="y", linestyle="--", alpha=0.35, color=grid_c)
    for spine in ax.spines.values():
        spine.set_edgecolor(grid_c)
