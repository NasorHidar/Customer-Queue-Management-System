import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from dataclasses import dataclass, field
from typing import List, Optional
import copy
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

@dataclass
class Customer:
    id: int
    arrival: int
    service: int
    priority: int = 0
    start: Optional[int] = None
    finish: Optional[int] = None
    remaining: Optional[int] = None

    def __post_init__(self):
        self.remaining = self.service

# ----------------- Scheduling Algorithms -----------------

def fcfs(customers: List[Customer]) -> List[Customer]:
    time = 0
    order = sorted(customers, key=lambda c: c.arrival)
    for c in order:
        if time < c.arrival:
            time = c.arrival
        c.start = time
        time += c.service
        c.finish = time
    return order

def sjf_nonpreemptive(customers: List[Customer]) -> List[Customer]:
    time = 0
    remaining = sorted(copy.deepcopy(customers), key=lambda x: x.arrival)
    finished = []
    while remaining:
        arrived = [c for c in remaining if c.arrival <= time]
        if not arrived:
            time = remaining[0].arrival
            arrived = [c for c in remaining if c.arrival <= time]
        next_c = min(arrived, key=lambda x: x.service)
        next_c.start = time
        time += next_c.service
        next_c.finish = time
        finished.append(next_c)
        remaining.remove(next_c)
    finished_sorted = sorted(finished, key=lambda x: x.id)
    return finished

def srtf_preemptive(customers: List[Customer]) -> List[Customer]:
    customers = copy.deepcopy(customers)
    time = 0
    timeline = []  
    remaining = sorted(customers, key=lambda x: x.arrival)
    ready: List[Customer] = []
    finished: List[Customer] = []

    while remaining or ready:
        while remaining and remaining[0].arrival <= time:
            ready.append(remaining.pop(0))
        if not ready:
            time = remaining[0].arrival
            continue
        curr = min(ready, key=lambda x: x.remaining)
        if curr.start is None:
            curr.start = time
        curr.remaining -= 1
        timeline.append((time, curr.id))
        time += 1
        while remaining and remaining[0].arrival <= time:
            ready.append(remaining.pop(0))
        if curr.remaining == 0:
            curr.finish = time
            finished.append(curr)
            ready.remove(curr)
    return finished

def priority_nonpreemptive(customers: List[Customer]) -> List[Customer]:
    time = 0
    remaining = sorted(copy.deepcopy(customers), key=lambda x: x.arrival)
    finished = []
    while remaining:
        arrived = [c for c in remaining if c.arrival <= time]
        if not arrived:
            time = remaining[0].arrival
            arrived = [c for c in remaining if c.arrival <= time]
        next_c = min(arrived, key=lambda x: x.priority)
        next_c.start = time
        time += next_c.service
        next_c.finish = time
        finished.append(next_c)
        remaining.remove(next_c)
    return finished

def round_robin(customers: List[Customer], quantum: int) -> List[Customer]:
    time = 0
    remaining = sorted(copy.deepcopy(customers), key=lambda x: x.arrival)
    queue: List[Customer] = []
    finished: List[Customer] = []
    while remaining or queue:
        while remaining and remaining[0].arrival <= time:
            queue.append(remaining.pop(0))
        if not queue:
            time = remaining[0].arrival
            continue
        c = queue.pop(0)
        if c.start is None:
            c.start = time
        run = min(quantum, c.remaining)
        c.remaining -= run
        time += run
        while remaining and remaining[0].arrival <= time:
            queue.append(remaining.pop(0))
        if c.remaining == 0:
            c.finish = time
            finished.append(c)
        else:
            queue.append(c)
    return finished

# ----------------- Metrics & Plotting -----------------

def compute_metrics(customers: List[Customer]) -> pd.DataFrame:
    rows = []
    for c in sorted(customers, key=lambda x: x.id):
        start = c.start if c.start is not None else 0
        finish = c.finish if c.finish is not None else start
        waiting = start - c.arrival
        turnaround = finish - c.arrival
        rows.append({
            'ID': c.id,
            'Arrival': c.arrival,
            'Service': c.service,
            'Priority': c.priority,
            'Start': start,
            'Finish': finish,
            'Waiting': waiting,
            'Turnaround': turnaround
        })
    df = pd.DataFrame(rows)
    return df


def plot_gantt(ax, customers: List[Customer], title: str = 'Gantt Chart'):
    ax.clear()
    for i, c in enumerate(sorted(customers, key=lambda x: x.id)):
        if c.start is None or c.finish is None:
            continue
        ax.barh(f"C{c.id}", c.finish - c.start, left=c.start)
        ax.text(c.start + 0.1, i, f"C{c.id} ({c.start}-{c.finish})", va='center')
    ax.set_xlabel('Time')
    ax.set_title(title)
    ax.grid(True, axis='x', linestyle='--', alpha=0.4)

# ----------------- GUI -----------------

class QueueGUI:
    def __init__(self, root):
        self.root = root
        root.title('Customer Queue Simulator')
        self.customers: List[Customer] = []
        self.next_id = 1
        self._build_ui()
        self._load_sample()

    def _build_ui(self):
        frm = ttk.Frame(self.root, padding=8)
        frm.pack(fill='both', expand=True)

        left = ttk.Frame(frm)
        left.pack(side='left', fill='y')

        # Entry box
        entry_box = ttk.LabelFrame(left, text='Add Customer')
        entry_box.pack(fill='x', pady=4)
        ttk.Label(entry_box, text='Arrival:').grid(row=0, column=0)
        self.arrival_var = tk.IntVar(value=0)
        ttk.Entry(entry_box, textvariable=self.arrival_var, width=6).grid(row=0, column=1)
        ttk.Label(entry_box, text='Service:').grid(row=0, column=2)
        self.service_var = tk.IntVar(value=1)
        ttk.Entry(entry_box, textvariable=self.service_var, width=6).grid(row=0, column=3)
        ttk.Label(entry_box, text='Priority:').grid(row=0, column=4)
        self.prio_var = tk.IntVar(value=1)
        ttk.Entry(entry_box, textvariable=self.prio_var, width=6).grid(row=0, column=5)
        ttk.Button(entry_box, text='Add', command=self.add_customer).grid(row=0, column=6, padx=4)

        # Customer list
        list_box = ttk.LabelFrame(left, text='Customers')
        list_box.pack(fill='both', expand=True, pady=4)
        cols = ('ID', 'Arrival', 'Service', 'Priority')
        self.tree = ttk.Treeview(list_box, columns=cols, show='headings', height=8)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=70, anchor='center')
        self.tree.pack(fill='both', expand=True)
        ttk.Button(list_box, text='Remove Selected', command=self.remove_selected).pack(pady=4)

        # Controls
        ctl = ttk.LabelFrame(left, text='Controls')
        ctl.pack(fill='x', pady=4)
        ttk.Label(ctl, text='Algorithm:').grid(row=0, column=0)
        self.algo_var = tk.StringVar(value='FCFS')
        algo_menu = ttk.Combobox(ctl, textvariable=self.algo_var, values=['FCFS','SJF','SRTF','Priority','Round Robin'], state='readonly', width=12)
        algo_menu.grid(row=0, column=1)
        ttk.Label(ctl, text='Quantum:').grid(row=0, column=2)
        self.quantum_var = tk.IntVar(value=2)
        ttk.Entry(ctl, textvariable=self.quantum_var, width=6).grid(row=0, column=3)
        ttk.Button(ctl, text='Run', command=self.run_simulation).grid(row=0, column=4, padx=4)
        ttk.Button(ctl, text='Export CSV', command=self.export_csv).grid(row=1, column=0, pady=4)
        ttk.Button(ctl, text='Save Plot', command=self.save_plot).grid(row=1, column=1, pady=4)
        ttk.Button(ctl, text='Clear', command=self.clear_customers).grid(row=1, column=2, pady=4)

        # Right pane for plot and table
        right = ttk.Frame(frm)
        right.pack(side='left', fill='both', expand=True)
        plot_frame = ttk.LabelFrame(right, text='Gantt Chart')
        plot_frame.pack(fill='both', expand=True, padx=4, pady=4)

        self.fig, self.ax = plt.subplots(figsize=(7,4))
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

        metrics_frame = ttk.LabelFrame(right, text='Metrics')
        metrics_frame.pack(fill='both', expand=True, padx=4, pady=4)
        self.metrics_tree = ttk.Treeview(metrics_frame, columns=('ID','Arrival','Service','Priority','Start','Finish','Waiting','Turnaround'), show='headings')
        for c in ('ID','Arrival','Service','Priority','Start','Finish','Waiting','Turnaround'):
            self.metrics_tree.heading(c, text=c)
            self.metrics_tree.column(c, width=90, anchor='center')
        self.metrics_tree.pack(fill='both', expand=True)

    def _load_sample(self):
        sample = [
            (0,5,2),
            (2,3,1),
            (4,1,4),
            (6,2,3),
        ]
        for a,s,p in sample:
            self._append_customer(a,s,p)
        self._refresh_tree()

    def _append_customer(self, arrival, service, priority):
        c = Customer(id=self.next_id, arrival=int(arrival), service=int(service), priority=int(priority))
        self.next_id += 1
        self.customers.append(c)

    def add_customer(self):
        try:
            a = int(self.arrival_var.get())
            s = int(self.service_var.get())
            p = int(self.prio_var.get())
        except Exception:
            messagebox.showerror('Invalid', 'Arrival, Service and Priority must be integers')
            return
        self._append_customer(a,s,p)
        self._refresh_tree()

    def remove_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        for s in sel:
            iid = int(self.tree.item(s,'values')[0])
            self.customers = [c for c in self.customers if c.id != iid]
        self._refresh_tree()

    def clear_customers(self):
        self.customers = []
        self.next_id = 1
        self._refresh_tree()
        self.ax.clear(); self.canvas.draw()
        for i in self.metrics_tree.get_children():
            self.metrics_tree.delete(i)

    def _refresh_tree(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for c in sorted(self.customers, key=lambda x: x.id):
            self.tree.insert('', 'end', values=(c.id, c.arrival, c.service, c.priority))

    def run_simulation(self):
        if not self.customers:
            messagebox.showwarning('No customers','Add customers before running')
            return
        algo = self.algo_var.get()
        cust_copy = copy.deepcopy(self.customers)
        if algo == 'FCFS':
            result = fcfs(cust_copy)
            title = 'FCFS'
        elif algo == 'SJF':
            result = sjf_nonpreemptive(cust_copy)
            title = 'SJF (non-preemptive)'
        elif algo == 'SRTF':
            result = srtf_preemptive(cust_copy)
            title = 'SRTF (preemptive)'
        elif algo == 'Priority':
            result = priority_nonpreemptive(cust_copy)
            title = 'Priority (non-preemptive)'
        elif algo == 'Round Robin':
            q = int(self.quantum_var.get())
            if q <= 0:
                messagebox.showerror('Invalid quantum','Quantum must be a positive integer')
                return
            result = round_robin(cust_copy, q)
            title = f'Round Robin (q={q})'
        else:
            messagebox.showerror('Unknown','Selected algorithm not implemented')
            return

        lookup = {c.id: c for c in result}
        
        output_customers = []
        for orig in sorted(self.customers, key=lambda x: x.id):
            if orig.id in lookup:
                c = lookup[orig.id]
                output_customers.append(c)
            else:
                placeholder = Customer(id=orig.id, arrival=orig.arrival, service=orig.service, priority=orig.priority)
                placeholder.start = 0
                placeholder.finish = 0
                output_customers.append(placeholder)

        df = compute_metrics(output_customers)
        self._show_metrics(df)
        plot_gantt(self.ax, output_customers, title)
        self.canvas.draw()
        self.last_df = df
        self.last_fig = self.fig

    def _show_metrics(self, df: pd.DataFrame):
        for i in self.metrics_tree.get_children():
            self.metrics_tree.delete(i)
        for _, row in df.iterrows():
            self.metrics_tree.insert('', 'end', values=(int(row['ID']), int(row['Arrival']), int(row['Service']), int(row['Priority']), int(row['Start']), int(row['Finish']), int(row['Waiting']), int(row['Turnaround'])))

    def export_csv(self):
        try:
            df = getattr(self, 'last_df', None)
            if df is None:
                messagebox.showwarning('Nothing to export','Run a simulation first')
                return
            path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files','*.csv')])
            if not path:
                return
            df.to_csv(path, index=False)
            messagebox.showinfo('Saved', f'CSV saved to {path}')
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def save_plot(self):
        try:
            fig = getattr(self, 'last_fig', None)
            if fig is None:
                messagebox.showwarning('No plot','Run a simulation first')
                return
            path = filedialog.asksaveasfilename(defaultextension='.png', filetypes=[('PNG image','*.png'), ('PDF','*.pdf')])
            if not path:
                return
            fig.savefig(path)
            messagebox.showinfo('Saved', f'Plot saved to {path}')
        except Exception as e:
            messagebox.showerror('Error', str(e))

# ----------------- Run -----------------

def main():
    root = tk.Tk()
    app = QueueGUI(root)
    root.mainloop()

if __name__ == '__main__':
    main()
