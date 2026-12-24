# Architecture Index

## Implementation Guide

This index is not the full contract. Do not implement from this file alone; follow the artifact paths below.

### Global artifacts
- `unit_graph.yaml`
  - who reads: all implementation workers
  - use: unit boundaries, entry points, dependencies, exported signatures
  - consume: find the assigned unit and follow source anchors and shared refs
- `shared_modules.yaml`
  - who reads: units using `customer-model`
  - use: shared fields and migration/copy strategy
  - consume: filter rows where `used_by_units` contains the assigned unit
- `wire_contracts.yaml`
  - who reads: desktop and visualization units
  - use: CSV, metrics export, and GUI input contracts
  - consume: filter rows where `unit` matches the assigned unit
- `cross_unit_state.yaml`
  - who reads: desktop-workspace and scheduling-engine
  - use: cross-unit customer-list flow
  - consume: filter rows where writer or reader is the assigned unit

### Unit: application-entrypoint
- external trigger: CLI process launch
- must read:
  - `units/application-entrypoint/behavior.yaml`
  - `units/application-entrypoint/bindings.yaml`
  - `units/application-entrypoint/unit_decomposition.yaml`
- relevant global rows:
  - `unit_graph.yaml` application-entrypoint row
- before DONE:
  - report artifact paths read
  - preserve the main-loop launch and Ctrl+C behavior
  - provide startup verification evidence

### Unit: desktop-workspace
- external trigger: Tkinter desktop page
- must read:
  - `units/desktop-workspace/behavior.yaml`
  - `units/desktop-workspace/bindings.yaml`
  - `units/desktop-workspace/unit_decomposition.yaml`
- relevant global rows:
  - `shared_modules.yaml` customer-model
  - `wire_contracts.yaml` rows for desktop-workspace
  - `cross_unit_state.yaml` customer-queue-passed-to-scheduler
- before DONE:
  - report artifact paths read
  - implement preserved validation and UI behaviors
  - note unresolved CSV/header/atomicity contracts
  - provide GUI smoke and test evidence

### Unit: scheduling-engine
- external trigger: public Python API
- must read:
  - `units/scheduling-engine/behavior.yaml`
  - `units/scheduling-engine/bindings.yaml`
  - `units/scheduling-engine/unit_decomposition.yaml`
- relevant global rows:
  - `shared_modules.yaml` customer-model
  - `cross_unit_state.yaml` customer-queue-passed-to-scheduler
- before DONE:
  - report artifact paths read
  - implement and verify every must-preserve branch and algorithm contract
  - test invalid quantum and algorithm edge cases
  - provide pytest evidence

### Unit: metrics-and-visualization
- external trigger: Python API and Matplotlib canvas
- must read:
  - `units/metrics-and-visualization/behavior.yaml`
  - `units/metrics-and-visualization/bindings.yaml`
  - `units/metrics-and-visualization/unit_decomposition.yaml`
- relevant global rows:
  - `shared_modules.yaml` customer-model
  - `wire_contracts.yaml` gantt-image-export
- before DONE:
  - report artifact paths read
  - preserve output columns and chart behavior
  - verify metric semantics, especially preemptive waiting
  - provide tests/build/plot evidence
