"""
queue_gui.py — Entry point for the Customer Queue Simulator.
"""
import tkinter as tk
from src.gui import QueueGUI


def main():
    root = tk.Tk()
    app = QueueGUI(root)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass  # Clean exit when terminal is closed or Ctrl+C is pressed


if __name__ == "__main__":
    main()
