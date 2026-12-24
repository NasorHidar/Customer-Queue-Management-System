# Tech Stack

- Language: Python
- Declared minimum runtime: Python 3.10 in `README.md:65`
- GUI: Tkinter / ttk
- Visualization: Matplotlib 3.8+
- DataFrames: pandas 2.0+
- Numeric support: NumPy 1.26+
- Tests: pytest 8.0+
- Build packaging:
  - No `pyproject.toml`, `setup.py`, or `setup.cfg`
  - No pinned application/runtime lockfile
  - Direct dependencies only in `requirements.txt`
- CI/developer automation:
  - No repository workflow or lint/type-check configuration found
- Runtime configuration:
  - No externalized application configuration file
  - GUI defaults and constants are defined in source
