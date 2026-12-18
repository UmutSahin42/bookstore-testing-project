# Property and load tests

The [requirement oracle](test_design.md) defines the expected rates, charges,
totals, and order transitions. The shared Python model computes those values
from the rules and tracks its own stock and orders. It never calls the application
to produce an expected result.

| ID | Property | Requirements |
| --- | --- | --- |
| H1 | The discount rate matches the reference rate for both flags and valid subtotals. | P2 |
| H2 | The shipping fee matches the reference fee for both flags and valid subtotals. | P3 |
| H3 | The total is an integer and matches the rounded-discount formula. | P4 |
| H4 | The total lies between zero and the undiscounted subtotal plus shipping. | P2, P4 |
| H5 | All three pricing functions reject negative subtotals with `ValueError`. | P1 |
| H6 | The state machine checks placement, shipping, and cancellation outcomes, stock conservation, stored totals, and preservation of state on rejection. | O1–O4, P4 |

Each property uses `derandomize=True`, `max_examples=200`, and `deadline=None`.
Derandomization makes the examples repeatable for the same test and Hypothesis
environment. Deadlines are disabled so a slower worker cannot fail a behavior
check. H6 allows 50 steps per example and reuses a small ID pool to exercise
duplicate IDs and invalid transitions.

## Seeded load and consistency run

The load test uses `random.Random(2026)` to generate 10,000 operations on initial
stock A=500, B=200, and C=0. It compares stock with the model after each operation,
checks the affected order on success, and compares snapshots after rejection.
Every 1,000 operations it checks all stored totals and independently adds the
quantities of placed and shipped orders back to current stock.

| Operation | Success | ValueError | KeyError | Total |
| --- | ---: | ---: | ---: | ---: |
| Place | 446 | 4,514 | 0 | 4,960 |
| Ship | 243 | 843 | 1,416 | 2,502 |
| Cancel | 203 | 837 | 1,498 | 2,538 |
| Total | 892 | 6,194 | 2,914 | 10,000 |

The three runs took 0.483 s, 0.483 s, and 0.474 s for the operation loop with
identical counts. The [load evidence](../evidence/06_load/load_run.txt) includes
throughput, rejection cases, and pytest durations. There is no performance
threshold in the requirements. The test reports elapsed time and asserts behavior.

```sh
python -m pytest -m load -s -q -p no:cacheprovider
python -m pytest -q -m 'not load'
```
