import os
import sys

import pytest


def _can_create_tk_root():
    if sys.platform.startswith("linux") and not (
        os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
    ):
        return False
    try:
        import tkinter as tk

        root = tk.Tk()
        root.destroy()
        return True
    except (ImportError, tk.TclError):
        return False


pytestmark = pytest.mark.skipif(
    not _can_create_tk_root(),
    reason="A desktop display or virtual X server is required",
)


def test_gui_creates_queue_and_clears_stale_results():
    import tkinter as tk

    from src.gui import QueueGUI

    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk cannot initialize in this environment: {error}")
    root.withdraw()
    gui = QueueGUI(root)

    assert gui.queue_state.next_id == 5
    assert len(gui.customers) == 4

    gui.queue_state.clear()
    gui.clear_customers()
    assert gui.customers == []
    assert gui.last_df is None
    assert gui.comparison_results is None

    gui._on_close()
    root.update_idletasks()


def test_gui_runs_and_cancels_animation():
    import tkinter as tk

    from src.gui import QueueGUI

    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk cannot initialize in this environment: {error}")
    root.withdraw()
    gui = QueueGUI(root)
    gui.queue_state.clear()
    gui._append_customer(0, 5, 2)
    gui.run_simulation()

    assert gui._last_custs
    gui.animate_gantt()
    assert gui._anim_after is not None

    gui._cancel_animation()
    assert gui._anim_after is None

    gui._on_close()
    root.update_idletasks()
