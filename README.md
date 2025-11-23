# Customer Queue Management System with Scheduling Algorithms (GUI)

This project is a Python-based **Customer Queue Management System** that simulates classical **CPU scheduling algorithms** using a clean and interactive **Tkinter GUI**. It includes real-time Gantt chart generation, per-customer statistics, export features, and multiple scheduling models — including the preemptive **SRTF (Shortest Remaining Time First)** algorithm.

---

## 🔧 Features

### ✔ Interactive GUI

* Add, edit, or remove customers.
* Input arrival time, burst time, and priority.
* Choose a scheduling algorithm from a dropdown.
* Supports Round Robin with a custom time quantum.

### ✔ Implemented Scheduling Algorithms

* **FCFS** (First Come First Serve)
* **SJF** (Shortest Job First, Non-preemptive)
* **SRTF** (Shortest Remaining Time First, Preemptive)
* **Priority Scheduling** (Non-preemptive)
* **Round Robin** (Preemptive, time-sliced)

### ✔ Real-Time Gantt Chart

* Embedded Matplotlib plot inside a Tkinter window.
* Updates instantly after each simulation.

### ✔ Automated Statistics

For every customer:

* Start Time
* Completion Time
* Waiting Time
* Turnaround Time
* Response Time (if implemented)

### ✔ Export Options

* Export statistics to **CSV**.
* Save Gantt chart as **PNG** or **PDF**.

---

## 🛠 Requirements

Install dependencies:

```bash
pip install matplotlib pandas
```

Tkinter comes with standard Python installations on Windows/Linux/macOS.

---

## ▶ How to Run

1. Place the project file: `queue_gui.py` in your working directory.
2. Open a terminal inside that directory.
3. Run:

```bash
python queue_gui.py
```

4. The GUI window will open.

---

## 📌 How to Use the Application

1. Enter customer details (Arrival Time, Burst Time, Priority).
2. Click **Add Customer** to include them in the queue.
3. Select a scheduling algorithm from the dropdown.
4. For Round Robin: enter a time quantum.
5. Click **Run Simulation**.
6. View:

   * Gantt chart
   * Statistics table
7. Export using the **Export Stats / Save Plot** buttons.

---

## 📘 Project Structure

```
queue_gui.py        # Main application (GUI + algorithms + plotting)
README              # Project documentation
```

---

## 🧠 Scheduling Models Summary

* **FCFS:** Processes handled in arrival order.
* **SJF:** Process with the smallest burst executes first.
* **SRTF:** Preemptive version of SJF using remaining time.
* **Priority:** Lower priority value = higher priority.
* **Round Robin:** Each process gets an equal CPU slice.

---

## 📊 Outputs

You will get:

* A visual Gantt chart of execution.
* A detailed table of calculated metrics.
* Optional CSV export for analysis.
* Optional PNG/PDF export of charts.

---

## 🚀 Future Improvements

* Add animation of scheduling execution.
* Dashboard with average waiting/turnaround comparisons.
* Add multi-core scheduling simulation.
* Implement preemptive priority scheduling.

---

## 📄 License

This project is for educational and academic use.

---

For enhancements or troubleshooting, feel free to request updates anytime.
