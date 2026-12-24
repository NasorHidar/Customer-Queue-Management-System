"""
gui.py — Premium Tkinter GUI for the Customer Queue Simulator.
"""

import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from .animation import build_execution_timeline
from .csv_io import parse_customer_csv
from .metrics import (
    compute_averages,
    compute_metrics,
    plot_comparison,
    plot_gantt,
)
from .models import Customer
from .queue_state import CustomerQueueState
from .scheduling_service import SchedulingService

# ── Anime crystal-HUD theme colours ──────────────────────────────────
DARK = {
    "bg": "#090b18",
    "fg": "#f2f5ff",
    "muted": "#8e96b8",
    "acc": "#6c63ff",
    "acc2": "#25d9ff",
    "pink": "#ff66c4",
    "frm": "#171a32",
    "panel": "#11142a",
    "sel": "#30365f",
    "edge": "#343b69",
}
LIGHT = {
    "bg": "#edf1ff",
    "fg": "#171a33",
    "muted": "#656b86",
    "acc": "#5b50d6",
    "acc2": "#168eb0",
    "pink": "#c54e96",
    "frm": "#ffffff",
    "panel": "#f8f9ff",
    "sel": "#cfd5ff",
    "edge": "#bbc2e8",
}

METRIC_COLS = (
    "ID",
    "Arrival",
    "Service",
    "Priority",
    "Start",
    "Finish",
    "Waiting",
    "Turnaround",
    "Response",
)
ALGOS = ["FCFS", "SJF", "SRTF", "Priority NP", "Priority P", "Round Robin"]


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
        self.root.title("Kira Queue Academy")
        self.root.geometry("1380x820")
        self.root.minsize(1060, 680)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.queue_state = CustomerQueueState()
        self.scheduling_service = SchedulingService()
        self.customers = self.queue_state.customers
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
        self._bind_shortcuts()
        self._load_sample()

    def _bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda _event: self._focus_add_customer())
        self.root.bind("<Control-Return>", lambda _event: self.run_simulation())
        self.root.bind("<Control-a>", lambda _event: self.run_comparison())
        self.root.bind("<Delete>", lambda _event: self.remove_selected())
        self.root.bind("<F1>", lambda _event: self._show_about())

    def _focus_add_customer(self):
        if hasattr(self, "arrival_entry"):
            self.arrival_entry.focus_set()
            self.arrival_entry.selection_range(0, tk.END)

    # ── Theme ────────────────────────────────────────────────────────
    def _t(self):
        return DARK if self.dark else LIGHT

    def _apply_theme(self):
        t = self._t()
        s = self.style
        bg, fg, acc, frm = t["bg"], t["fg"], t["acc"], t["frm"]
        s.configure("TFrame", background=bg)
        s.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI Semibold", 9))
        s.configure("Muted.TLabel", background=bg, foreground=t["muted"], font=("Segoe UI", 9))
        s.configure(
            "Title.TLabel",
            background=bg,
            foreground=fg,
            font=("Segoe UI Semibold", 20, "bold"),
        )
        s.configure(
            "Subtitle.TLabel",
            background=bg,
            foreground=t["acc2"],
            font=("Segoe UI", 9, "bold"),
        )
        s.configure("TLabelframe", background=t["panel"], foreground=fg, borderwidth=1)
        s.configure(
            "TLabelframe.Label",
            background=t["panel"],
            foreground=acc,
            font=("Segoe UI Semibold", 10, "bold"),
        )
        s.configure(
            "TButton",
            background=frm,
            foreground=fg,
            font=("Segoe UI Semibold", 9),
            padding=(10, 7),
            relief="raised",
            borderwidth=1,
        )
        s.map(
            "TButton",
            background=[("active", t["sel"]), ("pressed", acc)],
            foreground=[("active", fg), ("pressed", "white")],
            relief=[("pressed", "sunken")],
        )
        s.configure(
            "Accent.TButton",
            background=acc,
            foreground="white",
            font=("Segoe UI Semibold", 10, "bold"),
            padding=(12, 8),
            relief="raised",
            borderwidth=2,
        )
        s.map(
            "Accent.TButton",
            background=[("active", t["acc2"]), ("pressed", t["pink"])],
            foreground=[("active", "white"), ("pressed", "white")],
            relief=[("pressed", "sunken")],
        )
        s.configure(
            "TEntry",
            fieldbackground=frm,
            foreground=fg,
            insertcolor=t["acc2"],
            padding=(8, 7),
        )
        s.configure("TCombobox", fieldbackground=frm, foreground=fg)
        s.map("TCombobox", fieldbackground=[("readonly", frm)], foreground=[("readonly", fg)])
        s.configure(
            "Treeview",
            background=frm,
            foreground=fg,
            fieldbackground=frm,
            rowheight=28,
            font=("Segoe UI", 9),
        )
        s.configure(
            "Treeview.Heading",
            background=t["panel"],
            foreground=t["acc2"],
            font=("Segoe UI Semibold", 9, "bold"),
        )
        s.map(
            "Treeview",
            background=[("selected", acc)],
            foreground=[("selected", "white")],
        )
        s.configure("TNotebook", background=bg, borderwidth=0)
        s.configure(
            "TNotebook.Tab",
            background=t["panel"],
            foreground=t["muted"],
            padding=(16, 8),
            font=("Segoe UI Semibold", 9, "bold"),
        )
        s.map(
            "TNotebook.Tab",
            background=[("selected", acc)],
            foreground=[("selected", "white")],
        )
        s.configure(
            "Status.TLabel",
            background=t["panel"],
            foreground=t["acc2"],
            font=("Consolas", 9),
            padding=(12, 7),
        )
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
        fm.add_command(label="Export Results (CSV)", command=self.export_csv)
        fm.add_separator()
        fm.add_command(label="Save Gantt Chart", command=self.save_plot)
        fm.add_separator()
        fm.add_command(label="Exit", command=self._on_close)

        vm = tk.Menu(mb, tearoff=0)
        mb.add_cascade(label="View", menu=vm)
        vm.add_command(label="Toggle Dark / Light Mode", command=self.toggle_theme)

        hm = tk.Menu(mb, tearoff=0)
        mb.add_cascade(label="Help", menu=hm)
        hm.add_command(label="About", command=self._show_about)

    # ── Main UI ──────────────────────────────────────────────────────
    def _build_ui(self):
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=14, pady=10)

        self.header = ttk.Frame(self.main_frame)
        self.header.pack(fill="x", pady=(0, 10))

        title_group = ttk.Frame(self.header)
        title_group.pack(side="left")
        ttk.Label(title_group, text="✦ KIRA QUEUE", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            title_group,
            text="CPU SCHEDULER // ANIME ARENA",
            style="Subtitle.TLabel",
        ).pack(anchor="w")

        actions = ttk.Frame(self.header)
        actions.pack(side="right")
        ttk.Button(actions, text="☾ Theme", command=self.toggle_theme).pack(side="left", padx=4)
        ttk.Button(actions, text="？ Help", command=self._show_about).pack(side="left", padx=4)

        # Left sidebar
        self.left = ttk.Frame(self.main_frame, width=320)
        self.left.pack(side="left", fill="y", padx=(0, 10))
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

        r1 = ttk.Frame(af)
        r1.pack(fill="x", padx=6, pady=4)
        ttk.Label(r1, text="Arrival:").pack(side="left")
        self.arrival_var = tk.IntVar(value=0)
        self.arrival_entry = ttk.Entry(r1, textvariable=self.arrival_var, width=7)
        self.arrival_entry.pack(side="left", padx=(2, 10))
        ttk.Label(r1, text="Service:").pack(side="left")
        self.service_var = tk.IntVar(value=1)
        ttk.Entry(r1, textvariable=self.service_var, width=7).pack(side="left", padx=2)

        r2 = ttk.Frame(af)
        r2.pack(fill="x", padx=6, pady=(0, 6))
        ttk.Label(r2, text="Priority:").pack(side="left")
        self.prio_var = tk.IntVar(value=1)
        self.prio_entry = ttk.Entry(r2, textvariable=self.prio_var, width=7)
        self.prio_entry.pack(side="left", padx=2)
        self.prio_entry.bind("<Return>", lambda _event: self.add_customer())
        ttk.Button(r2, text="➕ Add", style="Accent.TButton", command=self.add_customer).pack(
            side="right"
        )

        # Customer list
        lf = ttk.LabelFrame(self.left, text="Customer Queue")
        lf.pack(fill="both", expand=True, pady=(0, 4))
        self.queue_count_var = tk.StringVar(value="0 units")
        count_label = ttk.Label(lf, textvariable=self.queue_count_var, style="Muted.TLabel")
        count_label.place(relx=1.0, x=-8, y=2, anchor="ne")

        self.tree = SortableTreeview(
            lf, columns=("ID", "Arrival", "Service", "Priority"), show="headings", height=9
        )
        for c in ("ID", "Arrival", "Service", "Priority"):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=60, anchor="center")
        self.tree.make_sortable()
        vsb = ttk.Scrollbar(lf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        bf = ttk.Frame(self.left)
        bf.pack(fill="x", pady=2)
        ttk.Button(bf, text="🗑 Remove Selected", command=self.remove_selected).pack(
            side="left", padx=2
        )
        ttk.Button(bf, text="🧹 Clear All", command=self.clear_customers).pack(side="left", padx=2)

        # Controls
        cf = ttk.LabelFrame(self.left, text="Simulation Controls")
        cf.pack(fill="x", pady=(0, 4))

        cr1 = ttk.Frame(cf)
        cr1.pack(fill="x", padx=6, pady=4)
        ttk.Label(cr1, text="Algorithm:").pack(side="left")
        self.algo_var = tk.StringVar(value="FCFS")
        self.algo_cb = ttk.Combobox(
            cr1, textvariable=self.algo_var, values=ALGOS, state="readonly", width=16
        )
        self.algo_cb.pack(side="left", padx=4)
        self.algo_cb.bind("<<ComboboxSelected>>", self._on_algo_change)

        cr2 = ttk.Frame(cf)
        cr2.pack(fill="x", padx=6, pady=(0, 4))
        self.quantum_lbl = ttk.Label(cr2, text="Quantum:")
        self.quantum_lbl.pack(side="left")
        self.quantum_var = tk.IntVar(value=2)
        self.quantum_entry = ttk.Entry(cr2, textvariable=self.quantum_var, width=6)
        self.quantum_entry.pack(side="left", padx=2)
        self._on_algo_change()  # set initial visibility

        cr3 = ttk.Frame(cf)
        cr3.pack(fill="x", padx=6, pady=(0, 6))
        ttk.Button(cr3, text="▶ Run", style="Accent.TButton", command=self.run_simulation).pack(
            side="left", padx=2
        )
        ttk.Button(cr3, text="⚡ Compare All", command=self.run_comparison).pack(
            side="left", padx=2
        )
        ttk.Button(cr3, text="🎬 Animate", command=self.animate_gantt).pack(side="left", padx=2)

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

        self.metrics_tree = SortableTreeview(mf, columns=METRIC_COLS, show="headings", height=6)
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
        top = ttk.Frame(parent)
        top.pack(fill="x", padx=6, pady=4)
        ttk.Label(top, text="Compare metric:").pack(side="left")
        self.cmp_metric_var = tk.StringVar(value="Waiting")
        ttk.Combobox(
            top,
            textvariable=self.cmp_metric_var,
            values=["Waiting", "Turnaround", "Response"],
            state="readonly",
            width=12,
        ).pack(side="left", padx=4)
        ttk.Button(top, text="🔄 Refresh Chart", command=self._refresh_cmp_chart).pack(
            side="left", padx=4
        )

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
        ttk.Label(self.root, textvariable=self.status_var, style="Status.TLabel", anchor="w").pack(
            fill="x", side="bottom", padx=0
        )

    def _status(self, msg: str):
        self.status_var.set(msg)

    # ── Sample data ──────────────────────────────────────────────────
    def _load_sample(self):
        for a, s, p in [(0, 5, 2), (2, 3, 1), (4, 1, 4), (6, 2, 3)]:
            self._append_customer(a, s, p)
        self._refresh_tree()

    def _append_customer(self, arrival, service, priority):
        return self.queue_state.add(int(arrival), int(service), int(priority))

    # ── Customer CRUD ────────────────────────────────────────────────
    def add_customer(self):
        try:
            a = int(self.arrival_var.get())
            s = int(self.service_var.get())
            p = int(self.prio_var.get())
        except (ValueError, tk.TclError):
            messagebox.showerror(
                "Invalid Input", "Arrival, Service, and Priority must be integers."
            )
            return
        if a < 0:
            messagebox.showerror("Invalid Input", "Arrival time must be ≥ 0.")
            return
        if s < 1:
            messagebox.showerror("Invalid Input", "Service time must be ≥ 1.")
            return
        self._append_customer(a, s, p)
        self._refresh_tree()
        customer = self.queue_state.list_customers()[-1]
        self._status(f"Customer C{customer.id} added (arrival={a}, service={s}, priority={p}).")

    def remove_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        for item in sel:
            cid = int(self.tree.item(item, "values")[0])
            self.queue_state.remove([cid])
        self._refresh_tree()
        self._status(f"Removed {len(sel)} customer(s).")

    def clear_customers(self):
        self.queue_state.clear()
        self._cancel_animation()
        self._last_custs = []
        self._last_title = ""
        self._refresh_tree()
        self.ax.clear()
        self.canvas.draw()
        for i in self.metrics_tree.get_children():
            self.metrics_tree.delete(i)
        self.last_df = None
        self.comparison_results = None
        for i in self.cmp_tree.get_children():
            self.cmp_tree.delete(i)
        self.cmp_ax.clear()
        self.cmp_canvas.draw()
        self._status("Queue cleared.")

    def _refresh_tree(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for c in sorted(self.customers, key=lambda x: x.id):
            self.tree.insert("", "end", values=(c.id, c.arrival, c.service, c.priority))
        count = len(self.customers)
        if hasattr(self, "queue_count_var"):
            self.queue_count_var.set(f"{count} unit{'s' if count != 1 else ''}")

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
        self._cancel_animation()
        algo = self.algo_var.get()
        try:
            q = int(self.quantum_var.get())
        except (ValueError, tk.TclError):
            messagebox.showerror(
                "Invalid Quantum", "Quantum must be an integer greater than or equal to 1."
            )
            return
        try:
            simulation = self.scheduling_service.run(
                algo,
                self.customers,
                quantum=q,
            )
        except ValueError as error:
            messagebox.showerror("Invalid Simulation", str(error))
            return

        self._last_custs = simulation.customers
        self._last_title = simulation.title
        df = simulation.metrics
        self.last_df = df
        self._show_metrics(df)
        plot_gantt(self.ax, simulation.customers, simulation.title, dark=self.dark)
        self.canvas.draw()
        avgs = compute_averages(df)
        self._status(
            f"{simulation.title} — Avg Wait: {avgs['Waiting']:.2f} "
            f"| Avg TAT: {avgs['Turnaround']:.2f} "
            f"| Avg Resp: {avgs['Response']:.2f}"
        )

    def _show_metrics(self, df):
        for i in self.metrics_tree.get_children():
            self.metrics_tree.delete(i)
        for _, row in df.iterrows():
            vals = tuple(int(row[c]) for c in METRIC_COLS)
            self.metrics_tree.insert("", "end", values=vals)
        # Average summary row (tagged)
        avgs = compute_averages(df)
        avg_row = (
            "AVG",
            "—",
            "—",
            "—",
            "—",
            "—",
            f"{avgs['Waiting']:.2f}",
            f"{avgs['Turnaround']:.2f}",
            f"{avgs['Response']:.2f}",
        )
        self.metrics_tree.insert("", "end", values=avg_row, tags=("avg",))
        self.metrics_tree.tag_configure("avg", background=self._t()["acc"], foreground="white")

    # ── Comparison ───────────────────────────────────────────────────
    def run_comparison(self):
        if not self.customers:
            messagebox.showwarning("No Customers", "Add customers before comparing.")
            return
        self._cancel_animation()
        try:
            q = max(1, int(self.quantum_var.get()))
        except (ValueError, tk.TclError):
            q = 2
        self.comparison_results = self.scheduling_service.compare(
            self.customers,
            quantum=q,
        )
        self._refresh_cmp_chart()
        self._refresh_cmp_table()
        self.nb.select(1)  # switch to Comparison tab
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
            self.cmp_tree.insert(
                "",
                "end",
                values=(
                    label,
                    f"{avgs['Waiting']:.3f}",
                    f"{avgs['Turnaround']:.3f}",
                    f"{avgs['Response']:.3f}",
                ),
            )

    # ── Animation ────────────────────────────────────────────────────
    def _cancel_animation(self):
        if self._anim_after:
            self.root.after_cancel(self._anim_after)
            self._anim_after = None

    def _on_close(self):
        self._cancel_animation()
        plt.close(self.fig)
        if hasattr(self, "cmp_fig"):
            plt.close(self.cmp_fig)
        self.root.destroy()

    def animate_gantt(self):
        if not self._last_custs:
            messagebox.showwarning("No Data", "Run a simulation first.")
            return
        self._cancel_animation()
        timeline = build_execution_timeline(self._last_custs)
        if not timeline:
            messagebox.showwarning("No Execution Data", "No CPU segments are available.")
            return

        def snapshot_through(finish_time):
            partial_customers = []
            for customer in sorted(self._last_custs, key=lambda item: item.id):
                visible_segments = [
                    segment
                    for segment in (
                        customer.execution_segments
                        or (
                            [(customer.start, customer.finish)]
                            if customer.start is not None and customer.finish is not None
                            else []
                        )
                    )
                    if segment[0] <= finish_time
                ]
                if not visible_segments:
                    continue
                clipped = [
                    (segment_start, min(segment_finish, finish_time))
                    for segment_start, segment_finish in visible_segments
                    if segment_start < finish_time
                ]
                if clipped:
                    snapshot = Customer(
                        id=customer.id,
                        arrival=customer.arrival,
                        service=customer.service,
                        priority=customer.priority,
                        start=clipped[0][0],
                        finish=clipped[-1][1],
                        remaining=0,
                        execution_segments=clipped,
                    )
                    partial_customers.append(snapshot)
            return partial_customers

        def step(index):
            self.ax.clear()
            if index >= len(timeline):
                plot_gantt(
                    self.ax,
                    self._last_custs,
                    self._last_title,
                    dark=self.dark,
                )
                self.canvas.draw()
                self._anim_after = None
                self._status("Animation complete.")
                return

            finish_time = timeline[index].finish
            partial = snapshot_through(finish_time)
            if partial:
                plot_gantt(
                    self.ax,
                    partial,
                    self._last_title + " (animating…)",
                    dark=self.dark,
                )
            self.canvas.draw()
            self._anim_after = self.root.after(600, lambda: step(index + 1))

        step(0)
        self._status("Animating Gantt chart…")

    # ── CSV Import/Export ─────────────────────────────────────────────
    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            rows = parse_customer_csv(path)
            count = 0
            for a, s, p in rows:
                self._append_customer(a, s, p)
                count += 1
            self._refresh_tree()
            self._status(f"Imported {count} customers from {path}.")
        except (OSError, UnicodeDecodeError, csv.Error, ValueError) as e:
            messagebox.showerror("Import Error", str(e))

    def export_csv(self):
        if self.last_df is None:
            messagebox.showwarning("Nothing to Export", "Run a simulation first.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")]
        )
        if not path:
            return
        try:
            self.last_df.to_csv(path, index=False)
            self._status(f"Results exported to {path}.")
        except (OSError, ValueError, TypeError) as e:
            messagebox.showerror("Export Error", str(e))

    def save_plot(self):
        if self.last_fig is None:
            messagebox.showwarning("No Plot", "Run a simulation first.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("PNG image", "*.png"), ("PDF", "*.pdf")]
        )
        if not path:
            return
        try:
            self.last_fig.savefig(path, bbox_inches="tight", dpi=150)
            self._status(f"Gantt chart saved to {path}.")
        except (OSError, ValueError) as e:
            messagebox.showerror("Save Error", str(e))

    # ── About ────────────────────────────────────────────────────────
    def _show_about(self):
        messagebox.showinfo(
            "About",
            "Kira Queue Academy\n"
            "Version 2.1 - 3D Anime Crystal HUD\n\n"
            "Algorithms: FCFS · SJF · SRTF · Priority NP · Priority P · Round Robin\n"
            "Features: Gantt chart · Metrics · Comparison · Animation · CSV I/O\n\n"
            "Shortcuts:\n"
            "Ctrl+N: Add customer field\n"
            "Ctrl+Enter: Run simulation\n"
            "Ctrl+A: Compare algorithms\n"
            "Delete: Remove selected customer",
        )
