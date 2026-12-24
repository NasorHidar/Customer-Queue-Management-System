<div align="center">

<h1>🖥️ Customer Queue Management System</h1>

<p>
  <strong>Version 3.0 - 3D Anime Crystal-HUD Interface</strong>
</p>

<p>
  <strong>A professional-grade CPU scheduling simulator with a premium dark-mode GUI, real-time Gantt charts, algorithm comparison, step-by-step animation, and full CSV I/O — built in pure Python.</strong>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Tkinter-GUI-green?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Matplotlib-Charts-orange?style=for-the-badge&logo=matplotlib"/>
  <img src="https://img.shields.io/badge/Pandas-Metrics-red?style=for-the-badge&logo=pandas"/>
  <img src="https://img.shields.io/badge/Version-3.0-brightblue?style=for-the-badge&logo=github"/>
  <img src="https://img.shields.io/badge/Tests-60%20Passing-brightgreen?style=for-the-badge&logo=pytest"/>
  <img src="https://img.shields.io/badge/License-Educational-lightgrey?style=for-the-badge"/>
</p>

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Algorithms](#-scheduling-algorithms)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Usage](#-usage)
- [Metrics Reference](#-metrics-reference)
- [Running Tests](#-running-tests)
- [Changelog](#-changelog)

---

## 🔭 Overview

The **Customer Queue Management System** simulates how different CPU scheduling strategies process a queue of customers (processes). It is designed as both an **interactive learning tool** and a **reference implementation** for classical scheduling theory.

The application allows you to:

- Define a set of customers with arrival time, service duration, and priority
- Select any of **6 scheduling algorithms** from a dropdown
- Instantly visualize execution as a **color-coded Gantt chart**
- Inspect per-customer metrics — Waiting, Turnaround, and Response Time
- **Compare all algorithms side-by-side** in a dedicated comparison tab
- **Animate** the Gantt chart bar-by-bar for step-by-step understanding
- **Import** customer sets from CSV and **export** results for further analysis

---

## ✨ Features

### ✦ 3D Anime Crystal-HUD GUI
- Neon dark arena theme by default with a clean light crystal theme
- Raised control panels, glowing accent buttons, and clear visual hierarchy
- Branded header, queue-unit counter, status feedback, and keyboard shortcuts
- Toggle themes from the header or `View → Toggle Dark / Light Mode`
- Built with native Tkinter + ttk and theme-aware Matplotlib charts for Windows, macOS, and Linux

### 📊 Real-Time Gantt Chart
- Color-coded bars — each customer gets a unique, perceptually distinct colour
- Centred labels inside bars (`start → finish`) with smart overflow for narrow bars
- Instantly redraws on every simulation run

### 🔍 Algorithm Comparison Tab
- **"⚡ Compare All"** button runs all 6 algorithms in one click
- Bar chart shows average Waiting / Turnaround / Response time per algorithm
- Summary table lists exact averages for quick side-by-side analysis

### 🎬 Step-by-Step Animation
- **"🎬 Animate"** button plays the Gantt chart customer-by-customer
- 600 ms per step — ideal for teaching or presentations

### 🗂️ Sortable Metrics Table
- Click **any column header** to sort ascending or descending (▲/▼ indicator)
- A highlighted **Average row** at the bottom shows mean Waiting, Turnaround, and Response time

### 📥 CSV Import / Export
- **Import**: `File → Import Customers (CSV)` — loads `Arrival`, `Service`, `Priority` columns
- **Export**: `File → Export Results (CSV)` — saves the full metrics DataFrame
- **Save Plot**: exports the current Gantt chart as PNG or PDF

### ✅ Robust Input Validation
- Rejects negative arrival times
- Rejects zero or negative service times
- Type-safe parsing with descriptive error dialogs

---

## 🧠 Scheduling Algorithms

| Algorithm | Preemptive | Strategy | Starvation Risk |
|---|:---:|---|:---:|
| **FCFS** — First Come First Serve | ❌ | Processes in strict arrival order | No |
| **SJF** — Shortest Job First | ❌ | Shortest burst-time job runs next | Yes |
| **SRTF** — Shortest Remaining Time First | ✅ | Preempts when a shorter job arrives | Yes |
| **Priority NP** — Priority (Non-preemptive) | ❌ | Lowest priority value runs next | Yes |
| **Priority P** — Priority (Preemptive) | ✅ | Preempts on higher-priority arrival | Yes |
| **Round Robin** | ✅ | Equal CPU time slices (configurable quantum) | No |

> **Priority convention:** a lower numeric value means *higher* priority (e.g. `1` runs before `3`).

---

## 📁 Project Structure

```
Customer-Queue-Management-System/
│
├── src/                        # Core application package
│   ├── __init__.py
│   ├── models.py               # Customer dataclass with metric properties
│   ├── algorithms.py           # All 6 scheduling algorithms + run_all()
│   ├── metrics.py              # compute_metrics(), plot_gantt(), plot_comparison()
│   ├── queue_state.py          # GUI-independent customer queue state
│   ├── scheduling_service.py   # Algorithm dispatch and metrics orchestration
│   ├── csv_io.py               # Strict, atomic customer CSV parsing
│   └── gui.py                  # Full QueueGUI — layout, controls, events
│
├── tests/                      # Test suite
│   ├── __init__.py
│   ├── test_algorithms.py      # Scheduling algorithm, metrics, and validation tests
│   └── test_csv_io.py          # Atomic CSV parsing and validation tests
│
├── queue_gui.py                # Entry point
├── pyproject.toml              # Package, pytest, and Ruff configuration
├── .github/workflows/tests.yml # CI test and lint workflow
├── requirements.txt            # Direct dependencies only
└── README.md
```

---

## ⚙️ Installation

### Prerequisites
- Python **3.10** or later
- Tkinter (bundled with standard Python on Windows, macOS, and most Linux distros)

### 1. Clone the repository
```bash
git clone https://github.com/your-username/Customer-Queue-Management-System.git
cd Customer-Queue-Management-System
```

### 2. (Optional) Create a virtual environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## ▶️ Usage

### Launch the application
```bash
python queue_gui.py
```

### Workflow
1. **Add customers** — enter Arrival, Service, and Priority values, then click **➕ Add**
2. **Select an algorithm** from the dropdown  
   *(for Round Robin, set the time Quantum — the field is hidden for other algorithms)*
3. Click **▶ Run** to simulate — the Gantt chart and metrics table update instantly
4. Click **⚡ Compare All** to benchmark all 6 algorithms simultaneously
5. Click **🎬 Animate** for a step-by-step Gantt playback
6. Use **File → Import Customers** to load a CSV, or **Export Results** to save metrics

### CSV Import Format
Your CSV file must contain these column headers (case-insensitive):

```csv
Arrival,Service,Priority
0,5,2
2,3,1
4,1,4
6,2,3
```

---

## 📐 Metrics Reference

| Metric | Formula | Description |
|---|---|---|
| **Start Time** | — | The moment a customer first receives service |
| **Finish Time** | — | The moment a customer completes service |
| **Waiting Time** | `Turnaround − Service` | Total time spent waiting outside CPU execution |
| **Turnaround Time** | `Finish − Arrival` | Total time from arrival to completion |
| **Response Time** | `Start − Arrival` | Time until the customer receives first service |

> Response time is the time until first CPU execution. Waiting time is the total time outside CPU execution, including preemption gaps.

---

## 🧪 Running Tests

The project ships with **60 pytest tests** covering algorithms, metrics, CSV validation, queue state, scheduling services, GUI lifecycle, packaging, edge cases, and regressions.

```bash
python -m pytest tests/ -v
```

Expected output:
```
collected 60 items

tests/test_algorithms.py::TestFCFS::test_order_and_start          PASSED
tests/test_algorithms.py::TestFCFS::test_finish_times             PASSED
...
tests/test_algorithms.py::TestEdgeCases::test_large_service_time  PASSED

========================= 60 passed in 3.09s =========================
```

### Test coverage areas

| Class | Tests | What is covered |
|---|:---:|---|
| `TestFCFS` | 6 | Order, start/finish times, waiting, idle gaps, same-arrival |
| `TestSJF` | 5 | Shortest-first ordering, sort-order bug regression |
| `TestSRTF` | 4 | Preemption, total time, fast-job completion |
| `TestPriorityNP` | 3 | Priority ordering, determinism |
| `TestPriorityP` | 4 | Preemption, waiting time ordering |
| `TestRoundRobin` | 5 | Quantum behaviour, total time, single customer |
| `TestRunAll` | 3 | All-algorithm runner correctness |
| `TestEdgeCases` | 3 | Single customer, idle CPU gap, large burst |
| `TestInputValidation` | 5 | Invalid quantum, arrival, and service values |
| `TestPreemptionMetrics` | 2 | Execution segments and waiting/response metrics |
| `TestMetricsValidation` | 1 | Rejection of unfinished scheduling results |
| `TestCSVIO` | 7 | Case-insensitive headers and strict, atomic imports |
| `TestCustomerQueueState` | 4 | Queue CRUD and atomic row append |
| `TestSchedulingService` | 4 | Algorithm dispatch and comparison |
| `TestPackaging` | 1 | Project metadata and pytest configuration |
| `TestExecutionTimeline` | 1 | Chronological Gantt animation |
| `TestGUIIntegration` | 2 | Tkinter lifecycle and GUI state behavior |

---

## 📝 Changelog

### v3.0 — December 2026
- ✦ Redesigned the GUI as a 3D-inspired anime crystal-HUD interface
- 🆕 Kira Queue Academy branded header and arena-style visual hierarchy
- 🆕 Neon dark theme with cyan, purple, and pink accents
- 🆕 Clean light crystal theme
- 🆕 Queue unit counter and improved status feedback
- 🆕 Keyboard shortcuts for customer entry, simulation, comparison, deletion, and help
- 🆕 Chronological CPU-segment Gantt animation
- 🆕 GUI lifecycle cleanup and stale-state clearing
- 🆕 Testable queue state and scheduling service modules
- 🆕 Strict atomic CSV handling and preemptive execution metrics
- 🆕 `pyproject.toml` packaging and `queue-simulator` console entry point
- 🆕 Linux, macOS, and Windows CI test workflow
- 🆕 60-test pytest suite

### v2.0 — May 2026
- ✅ **Fixed** SJF returning results in wrong order (unsorted `finished` list)
- ✅ **Fixed** overly broad `except Exception` replaced with specific handlers
- ✅ **Fixed** missing input validation for arrival and service times
- ✅ **Fixed** uninitialized `last_df` / `last_fig` attributes
- ✅ **Implemented** Response Time metric (was documented but missing)
- 🆕 Preemptive Priority Scheduling algorithm
- 🆕 Algorithm Comparison tab with bar chart and summary table
- 🆕 Step-by-step Gantt animation
- 🆕 Dark / Light theme toggle
- 🆕 Color-coded Gantt bars with smart label placement
- 🆕 Sortable metrics columns (click header)
- 🆕 Average summary row in metrics table
- 🆕 CSV import support
- 🆕 Menu bar with File / View / Help
- 🆕 Live status bar
- 🆕 Dynamic Quantum field (only visible for Round Robin)
- 🆕 Modular architecture (`src/` package)
- 🆕 33-test pytest suite

### v1.0 — Initial Release
- FCFS, SJF, SRTF, Priority NP, Round Robin
- Single-file Tkinter GUI with embedded Gantt chart
- CSV export and PNG/PDF plot export

---

## 📄 License

This project is provided for **educational and academic use**.  
Feel free to fork, extend, and learn from it.
