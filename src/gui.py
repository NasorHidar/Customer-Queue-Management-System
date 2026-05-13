"""
gui.py — Premium Tkinter GUI for the Customer Queue Simulator.
"""
import copy
import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from .algorithms import (
    fcfs, priority_nonpreemptive, priority_preemptive,
    round_robin, run_all, sjf_nonpreemptive, srtf_preemptive,
)
from .metrics import (
    compute_averages, compute_metrics, plot_comparison, plot_gantt,
)
from .models import Customer

# ── Theme colours ────────────────────────────────────────────────────
DARK  = {"bg": "#1e1e2e", "fg": "#cdd6f4", "acc": "#89b4fa", "frm": "#313244", "sel": "#45475a"}
LIGHT = {"bg": "#f0f0f5", "fg": "#1c1c1e", "acc": "#0a84ff", "frm": "#ffffff", "sel": "#d0d8ff"}

METRIC_COLS = ("ID","Arrival","Service","Priority","Start","Finish","Waiting","Turnaround","Response")
ALGOS = ["FCFS","SJF","SRTF","Priority NP","Priority P","Round Robin"]


# ── Sortable Treeview ─────────────────────────────────────────────────
class SortableTreeview(ttk.Treeview):
    def __init__(self, master, **kw):
        super().__init__(master, **kw)
        self._col = None
        self._rev = False

    def make_sortable(self):
        for col in self["columns"]:
            self.heading(col, text=col, command=lambda c=col: self._sort(c))

    def _sort(self, col):
        self._rev = (not self._rev) if self._col == col else False
        self._col = col
        data = [(self.set(r, col), r) for r in self.get_children("")]
        try:
            data.sort(key=lambda x: float(x[0]), reverse=self._rev)
        except ValueError:
            data.sort(key=lambda x: x[0], reverse=self._rev)
        for i, (_, r) in enumerate(data):
            self.move(r, "", i)
        arrow = " ▲" if not self._rev else " ▼"
        for c in self["columns"]:
            self.heading(c, text=c)
        self.heading(col, text=col + arrow)


# ── Main Application ──────────────────────────────────────────────────
class QueueGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Customer Queue Simulator")
        self.root.geometry("1280x780")
        self.root.minsize(960, 620)

        self.customers: List[Customer] = []
        self.next_id = 1
        self.last_df = None
        self.last_fig = None
        self.comparison_results: Optional[Dict] = None
        self.dark = True
        self._anim_after = None
        self._last_custs: List[Customer] = []
        self._last_title: str = ""

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self._apply_theme()
        self._build_menu()
        self._build_ui()
        self._build_statusbar()
        self._load_sample()

    # ── Theme ────────────────────────────────────────────────────────
    def _t(self):
        return DARK if self.dark else LIGHT

    def _apply_theme(self):
        t = self._t()
        s = self.style
        bg, fg, acc, frm = t["bg"], t["fg"], t["acc"], t["frm"]
        s.configure("TFrame",        background=bg)
        s.configure("TLabel",        background=bg, foreground=fg, font=("Segoe UI", 9))
        s.configure("TLabelframe",   background=bg, foreground=fg)
        s.configure("TLabelframe.Label", background=bg, foreground=acc, font=("Segoe UI", 9, "bold"))
        s.configure("TButton",       background=frm, foreground=fg, font=("Segoe UI", 9), padding=4)
        s.map("TButton",             background=[("active", acc)], foreground=[("active", "white")])
        s.configure("Accent.TButton",background=acc, foreground="white", font=("Segoe UI", 9, "bold"), padding=4)
        s.map("Accent.TButton",      background=[("active", acc)])
        s.configure("TEntry",        fieldbackground=frm, foreground=fg, insertcolor=fg)
        s.configure("TCombobox",     fieldbackground=frm, foreground=fg)
        s.map("TCombobox",           fieldbackground=[("readonly", frm)], foreground=[("readonly", fg)])
        s.configure("Treeview",      background=frm, foreground=fg, fieldbackground=frm,
                                     rowheight=22, font=("Segoe UI", 9))
        s.configure("Treeview.Heading", background=bg, foreground=acc, font=("Segoe UI", 9, "bold"))
        s.map("Treeview",            background=[("selected", acc)], foreground=[("selected", "white")])
        s.configure("TNotebook",     background=bg)
        s.configure("TNotebook.Tab", background=frm, foreground=fg, padding=[10, 4], font=("Segoe UI", 9))
        s.map("TNotebook.Tab",       background=[("selected", acc)], foreground=[("selected", "white")])
        s.configure("Status.TLabel", background=t["sel"], foreground=fg, font=("Segoe UI", 8))
        self.root.configure(bg=t["bg"])
        if hasattr(self, "main_frame"):
            self._refresh_widget_bg(self.root, t["bg"])

    def _refresh_widget_bg(self, widget, bg):
        try:
            widget.configure(bg=bg)
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            self._refresh_widget_bg(child, bg)

    def toggle_theme(self):
        self.dark = not self.dark
        self._apply_theme()
        if self.last_fig and hasattr(self, "canvas"):
            if self.last_df is not None:
                self._replot()
        if self.comparison_results and hasattr(self, "cmp_ax"):
            self._refresh_cmp_chart()

    def _replot(self):
        plot_gantt(self.ax, self._last_custs, self._last_title, dark=self.dark)
        self.canvas.draw()

    # ── Menu ─────────────────────────────────────────────────────────
    def _build_menu(self):
        mb = tk.Menu(self.root)
        self.root.config(menu=mb)

        fm = tk.Menu(mb, tearoff=0)
        mb.add_cascade(label="File", menu=fm)
        fm.add_command(label="Import Customers (CSV)", command=self.import_csv)
        fm.add_command(label="Export Results (CSV)",   command=self.export_csv)
        fm.add_separator()
        fm.add_command(label="Save Gantt Chart",       command=self.save_plot)
        fm.add_separator()
        fm.add_command(label="Exit",                   command=self.root.quit)

        vm = tk.Menu(mb, tearoff=0)
        mb.add_cascade(label="View", menu=vm)
        vm.add_command(label="Toggle Dark / Light Mode", command=self.toggle_theme)

        hm = tk.Menu(mb, tearoff=0)
        mb.add_cascade(label="Help", menu=hm)
        hm.add_command(label="About", command=self._show_about)

    # ── Main UI ──────────────────────────────────────────────────────
    def _build_ui(self):
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=8, pady=4)

        # Left sidebar
        self.left = ttk.Frame(self.main_frame, width=295)
        self.left.pack(side="left", fill="y", padx=(0, 6))
        self.left.pack_propagate(False)

        # Right content
        self.right = ttk.Frame(self.main_frame)
        self.right.pack(side="left", fill="both", expand=True)

        self._build_left()
        self._build_right()

    def _build_left(self):
        # Add Customer
        af = ttk.LabelFrame(self.left, text="Add Customer")
        af.pack(fill="x", pady=(0, 4))

        r1 = ttk.Frame(af); r1.pack(fill="x", padx=6, pady=4)
        ttk.Label(r1, text="Arrival:").pack(side="left")
        self.arrival_var = tk.IntVar(value=0)
        ttk.Entry(r1, textvariable=self.arrival_var, width=7).pack(side="left", padx=(2, 10))
        ttk.Label(r1, text="Service:").pack(side="left")
        self.service_var = tk.IntVar(value=1)
        ttk.Entry(r1, textvariable=self.service_var, width=7).pack(side="left", padx=2)

        r2 = ttk.Frame(af); r2.pack(fill="x", padx=6, pady=(0, 6))
        ttk.Label(r2, text="Priority:").pack(side="left")
        self.prio_var = tk.IntVar(value=1)
        ttk.Entry(r2, textvariable=self.prio_var, width=7).pack(side="left", padx=2)
        ttk.Button(r2, text="➕ Add", style="Accent.TButton",
                   command=self.add_customer).pack(side="right")

        # Customer list
        lf = ttk.LabelFrame(self.left, text="Customer Queue")
        lf.pack(fill="both", expand=True, pady=(0, 4))

        self.tree = SortableTreeview(lf, columns=("ID","Arrival","Service","Priority"),
                                     show="headings", height=9)
        for c in ("ID","Arrival","Service","Priority"):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=60, anchor="center")
        self.tree.make_sortable()
        vsb = ttk.Scrollbar(lf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        bf = ttk.Frame(self.left); bf.pack(fill="x", pady=2)
        ttk.Button(bf, text="🗑 Remove Selected", command=self.remove_selected).pack(side="left", padx=2)
        ttk.Button(bf, text="🧹 Clear All",       command=self.clear_customers).pack(side="left", padx=2)

        # Controls
        cf = ttk.LabelFrame(self.left, text="Simulation Controls")
        cf.pack(fill="x", pady=(0, 4))

        cr1 = ttk.Frame(cf); cr1.pack(fill="x", padx=6, pady=4)
        ttk.Label(cr1, text="Algorithm:").pack(side="left")
        self.algo_var = tk.StringVar(value="FCFS")
        self.algo_cb = ttk.Combobox(cr1, textvariable=self.algo_var, values=ALGOS,
                                    state="readonly", width=16)
        self.algo_cb.pack(side="left", padx=4)
        self.algo_cb.bind("<<ComboboxSelected>>", self._on_algo_change)

        cr2 = ttk.Frame(cf); cr2.pack(fill="x", padx=6, pady=(0, 4))
        self.quantum_lbl = ttk.Label(cr2, text="Quantum:")
        self.quantum_lbl.pack(side="left")
        self.quantum_var = tk.IntVar(value=2)
        self.quantum_entry = ttk.Entry(cr2, textvariable=self.quantum_var, width=6)
        self.quantum_entry.pack(side="left", padx=2)
        self._on_algo_change()   # set initial visibility

        cr3 = ttk.Frame(cf); cr3.pack(fill="x", padx=6, pady=(0, 6))
        ttk.Button(cr3, text="▶ Run",     style="Accent.TButton", command=self.run_simulation).pack(side="left", padx=2)
        ttk.Button(cr3, text="⚡ Compare All", command=self.run_comparison).pack(side="left", padx=2)
        ttk.Button(cr3, text="🎬 Animate",    command=self.animate_gantt).pack(side="left", padx=2)

    def _build_right(self):
        self.nb = ttk.Notebook(self.right)
        self.nb.pack(fill="both", expand=True)

        # Tab 1 — Simulator
        sim_tab = ttk.Frame(self.nb)
        self.nb.add(sim_tab, text="  📊 Simulator  ")
        self._build_sim_tab(sim_tab)

        # Tab 2 — Comparison
        cmp_tab = ttk.Frame(self.nb)
        self.nb.add(cmp_tab, text="  🔍 Comparison  ")
        self._build_cmp_tab(cmp_tab)

    def _build_sim_tab(self, parent):
        # Gantt pane
        gf = ttk.LabelFrame(parent, text="Gantt Chart")
        gf.pack(fill="both", expand=True, padx=4, pady=4)

        self.fig, self.ax = plt.subplots(figsize=(8, 3.5))
        self.fig.set_facecolor(self._t()["bg"])
        self.canvas = FigureCanvasTkAgg(self.fig, master=gf)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.last_fig = self.fig

        # Metrics pane
        mf = ttk.LabelFrame(parent, text="Metrics")
        mf.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        self.metrics_tree = SortableTreeview(mf, columns=METRIC_COLS,
                                             show="headings", height=6)
        for c in METRIC_COLS:
            self.metrics_tree.heading(c, text=c)
            self.metrics_tree.column(c, width=85, anchor="center")
        self.metrics_tree.make_sortable()
        mvsb = ttk.Scrollbar(mf, orient="vertical", command=self.metrics_tree.yview)
        self.metrics_tree.configure(yscrollcommand=mvsb.set)
        self.metrics_tree.pack(side="left", fill="both", expand=True)
        mvsb.pack(side="right", fill="y")

    def _build_cmp_tab(self, parent):
        # Metric selector
        top = ttk.Frame(parent); top.pack(fill="x", padx=6, pady=4)
        ttk.Label(top, text="Compare metric:").pack(side="left")
        self.cmp_metric_var = tk.StringVar(value="Waiting")
        ttk.Combobox(top, textvariable=self.cmp_metric_var,
                     values=["Waiting","Turnaround","Response"],
                     state="readonly", width=12).pack(side="left", padx=4)
        ttk.Button(top, text="🔄 Refresh Chart", command=self._refresh_cmp_chart).pack(side="left", padx=4)

        # Chart
        cf = ttk.LabelFrame(parent, text="Average Metric Comparison")
        cf.pack(fill="both", expand=True, padx=4, pady=4)
        self.cmp_fig, self.cmp_ax = plt.subplots(figsize=(8, 3))
        self.cmp_fig.set_facecolor(self._t()["bg"])
        self.cmp_canvas = FigureCanvasTkAgg(self.cmp_fig, master=cf)
        self.cmp_canvas.get_tk_widget().pack(fill="both", expand=True)

        # Summary table
        sf = ttk.LabelFrame(parent, text="Average Summary Table")
        sf.pack(fill="x", padx=4, pady=(0, 4))
        cmp_cols = ("Algorithm", "Avg Waiting", "Avg Turnaround", "Avg Response")
        self.cmp_tree = ttk.Treeview(sf, columns=cmp_cols, show="headings", height=6)
        for c in cmp_cols:
            self.cmp_tree.heading(c, text=c)
            self.cmp_tree.column(c, width=140, anchor="center")
        self.cmp_tree.pack(fill="x", expand=True)

    def _build_statusbar(self):
        self.status_var = tk.StringVar(value="Ready — load customers and run a simulation.")
        ttk.Label(self.root, textvariable=self.status_var,
                  style="Status.TLabel", anchor="w").pack(fill="x", side="bottom", padx=0)

    def _status(self, msg: str):
        self.status_var.set(msg)

    # ── Sample data ──────────────────────────────────────────────────
    def _load_sample(self):
        for a, s, p in [(0, 5, 2), (2, 3, 1), (4, 1, 4), (6, 2, 3)]:
            self._append_customer(a, s, p)
        self._refresh_tree()

    def _append_customer(self, arrival, service, priority):
        self.customers.append(
            Customer(id=self.next_id, arrival=int(arrival),
                     service=int(service), priority=int(priority))
        )
        self.next_id += 1

    # ── Customer CRUD ────────────────────────────────────────────────
    def add_customer(self):
        try:
            a = int(self.arrival_var.get())
            s = int(self.service_var.get())
            p = int(self.prio_var.get())
        except (ValueError, tk.TclError):
            messagebox.showerror("Invalid Input", "Arrival, Service, and Priority must be integers.")
            return
        if a < 0:
            messagebox.showerror("Invalid Input", "Arrival time must be ≥ 0.")
            return
        if s < 1:
            messagebox.showerror("Invalid Input", "Service time must be ≥ 1.")
            return
        self._append_customer(a, s, p)
        self._refresh_tree()
        self._status(f"Customer C{self.next_id - 1} added (arrival={a}, service={s}, priority={p}).")

    def remove_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        for item in sel:
            cid = int(self.tree.item(item, "values")[0])
            self.customers = [c for c in self.customers if c.id != cid]
        self._refresh_tree()
        self._status(f"Removed {len(sel)} customer(s).")

    def clear_customers(self):
        self.customers = []
        self.next_id = 1
        self._last_custs = []
        self._last_title = ""
        self._refresh_tree()
        self.ax.clear(); self.canvas.draw()
        for i in self.metrics_tree.get_children():
            self.metrics_tree.delete(i)
        self.last_df = None
        self._status("Queue cleared.")

    def _refresh_tree(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for c in sorted(self.customers, key=lambda x: x.id):
            self.tree.insert("", "end", values=(c.id, c.arrival, c.service, c.priority))

    # ── Algorithm visibility ─────────────────────────────────────────
    def _on_algo_change(self, _=None):
        show = self.algo_var.get() == "Round Robin"
        state = "normal" if show else "disabled"
        self.quantum_lbl.configure(foreground=self._t()["acc"] if show else self._t()["sel"])
        self.quantum_entry.configure(state=state)

    # ── Run Simulation ───────────────────────────────────────────────
    def run_simulation(self):
        if not self.customers:
            messagebox.showwarning("No Customers", "Add customers before running.")
            return
        algo = self.algo_var.get()
        cust_copy = copy.deepcopy(self.customers)
        q = int(self.quantum_var.get())

        dispatch = {
            "FCFS":          (lambda c: fcfs(c),                             "FCFS"),
            "SJF":           (lambda c: sjf_nonpreemptive(c),                "SJF — Non-preemptive"),
            "SRTF":          (lambda c: srtf_preemptive(c),                  "SRTF — Preemptive"),
            "Priority NP":   (lambda c: priority_nonpreemptive(c),           "Priority — Non-preemptive"),
            "Priority P":    (lambda c: priority_preemptive(c),              "Priority — Preemptive"),
            "Round Robin":   (lambda c: round_robin(c, q),                   f"Round Robin (q={q})"),
        }
        if algo not in dispatch:
            messagebox.showerror("Unknown Algorithm", "Selected algorithm is not implemented.")
            return
        if algo == "Round Robin" and q < 1:
            messagebox.showerror("Invalid Quantum", "Quantum must be ≥ 1.")
            return

        fn, title = dispatch[algo]
        result = fn(cust_copy)
        self._last_custs = result
        self._last_title = title

        df = compute_metrics(result)
        self.last_df = df
        self._show_metrics(df)
        plot_gantt(self.ax, result, title, dark=self.dark)
        self.canvas.draw()
        avgs = compute_averages(df)
        self._status(f"{title} — Avg Wait: {avgs['Waiting']:.2f} | Avg TAT: {avgs['Turnaround']:.2f} | Avg Resp: {avgs['Response']:.2f}")

    def _show_metrics(self, df):
        for i in self.metrics_tree.get_children():
            self.metrics_tree.delete(i)
        for _, row in df.iterrows():
            vals = tuple(int(row[c]) for c in METRIC_COLS)
            self.metrics_tree.insert("", "end", values=vals)
        # Average summary row (tagged)
        avgs = compute_averages(df)
        avg_row = ("AVG", "—", "—", "—", "—", "—",
                   f"{avgs['Waiting']:.2f}", f"{avgs['Turnaround']:.2f}", f"{avgs['Response']:.2f}")
        self.metrics_tree.insert("", "end", values=avg_row, tags=("avg",))
        self.metrics_tree.tag_configure("avg", background=self._t()["acc"],
                                        foreground="white")

    # ── Comparison ───────────────────────────────────────────────────
    def run_comparison(self):
        if not self.customers:
            messagebox.showwarning("No Customers", "Add customers before comparing.")
            return
        try:
            q = max(1, int(self.quantum_var.get()))
        except (ValueError, tk.TclError):
            q = 2
        self.comparison_results = run_all(self.customers, quantum=q)
        self._refresh_cmp_chart()
        self._refresh_cmp_table()
        self.nb.select(1)   # switch to Comparison tab
        self._status("Comparison complete — all 6 algorithms executed.")

    def _refresh_cmp_chart(self):
        if not self.comparison_results:
            return
        metric = self.cmp_metric_var.get()
        plot_comparison(self.cmp_ax, self.comparison_results, metric, dark=self.dark)
        self.cmp_canvas.draw()

    def _refresh_cmp_table(self):
        for i in self.cmp_tree.get_children():
            self.cmp_tree.delete(i)
        for label, custs in self.comparison_results.items():
            df = compute_metrics(custs)
            avgs = compute_averages(df)
            self.cmp_tree.insert("", "end", values=(
                label,
                f"{avgs['Waiting']:.3f}",
                f"{avgs['Turnaround']:.3f}",
                f"{avgs['Response']:.3f}",
            ))

    # ── Animation ────────────────────────────────────────────────────
    def animate_gantt(self):
        if not self._last_custs:
            messagebox.showwarning("No Data", "Run a simulation first.")
            return
        if self._anim_after:
            self.root.after_cancel(self._anim_after)
        custs = sorted(self._last_custs, key=lambda x: x.id)

        def step(idx):
            self.ax.clear()
            partial = custs[:idx]
            if partial:
                plot_gantt(self.ax, partial, self._last_title + " (animating…)", dark=self.dark)
            self.canvas.draw()
            if idx < len(custs):
                self._anim_after = self.root.after(600, lambda: step(idx + 1))
            else:
                plot_gantt(self.ax, custs, self._last_title, dark=self.dark)
                self.canvas.draw()
                self._status("Animation complete.")

        step(0)
        self._status("Animating Gantt chart…")

    # ── CSV Import/Export ─────────────────────────────────────────────
    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            with open(path, newline="") as f:
                reader = csv.DictReader(f)
                count = 0
                for row in reader:
                    a = int(float(row.get("Arrival", row.get("arrival", 0))))
                    s = int(float(row.get("Service", row.get("service", 1))))
                    p = int(float(row.get("Priority", row.get("priority", 0))))
                    if s < 1:
                        s = 1
                    self._append_customer(a, s, p)
                    count += 1
            self._refresh_tree()
            self._status(f"Imported {count} customers from {path}.")
        except Exception as e:
            messagebox.showerror("Import Error", str(e))

    def export_csv(self):
        if self.last_df is None:
            messagebox.showwarning("Nothing to Export", "Run a simulation first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            self.last_df.to_csv(path, index=False)
            self._status(f"Results exported to {path}.")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    def save_plot(self):
        if self.last_fig is None:
            messagebox.showwarning("No Plot", "Run a simulation first.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG image", "*.png"), ("PDF", "*.pdf")])
        if not path:
            return
        try:
            self.last_fig.savefig(path, bbox_inches="tight", dpi=150)
            self._status(f"Gantt chart saved to {path}.")
        except Exception as e:
            messagebox.showerror("Save Error", str(e))

    # ── About ────────────────────────────────────────────────────────
    def _show_about(self):
        messagebox.showinfo(
            "About",
            "Customer Queue Management System\n"
            "Version 2.0\n\n"
            "Algorithms: FCFS · SJF · SRTF · Priority NP · Priority P · Round Robin\n"
            "Features: Gantt chart · Metrics · Comparison · Animation · CSV I/O\n\n"
            "Built with Python · Tkinter · Matplotlib · Pandas"
        )
