# Flaky-test demonstration

Run the demo from the project root:

```sh
python -m pip install -r requirements.txt -r flaky_demo/requirements-demo.txt
python flaky_demo/run_flaky_demo.py
```

The shared-state tests pass alone. Together, the stock reader fails when it follows
the writer. The runner permutes the two tests with `pytest-randomly` seeds 1–10.
A function-scoped fixture gives each repaired test a fresh store.

The uncontrolled-randomness test sometimes requests 11 or 12 units from stock 10.
The runner starts a new process per trial with the random-order plugin disabled.
The repair uses a local seeded generator over legal quantities and explicit tests
for quantities 1, 10, and 11. The seeded case supplements those fixed boundaries.

The runner records every trial in [runs.md](../evidence/07_flaky/runs.md) and
[runs.csv](../evidence/07_flaky/runs.csv). To run an individual order-dependent file,
select it explicitly:

```sh
python -m pytest -q -p randomly --randomly-seed=1 flaky_demo/demo_shared_state_before.py
```

Ordinary pytest discovery uses `testpaths = ["tests"]`. Demo filenames also fall
outside pytest's default patterns.
