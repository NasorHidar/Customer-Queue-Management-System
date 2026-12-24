# Data Model

## Customer

Source: `src/models.py:9`

- `id: int`
- `arrival: int`
- `service: int`
- `priority: int = 0`
- `start: Optional[int]`
- `finish: Optional[int]`
- `remaining: Optional[int]`

`remaining` is initialized to `service` in `src/models.py:20`.
The model has no persistence/ORM mapping and no database transaction boundary.

## Key Entity

- `Customer`: in-memory scheduling work item used as input, mutable simulation state, and metrics/export row.
