# Flaky-test investigation

The [demo runner](../flaky_demo/README.md) ran each example from a fresh process.
The results below come from the [per-run evidence](../evidence/07_flaky/runs.md).

| Cause | Before, pass/fail | After, pass/fail | Repair |
| --- | ---: | ---: | --- |
| Shared store between tests | 8/2 | 10/0 | Function-scoped fixture returns a fresh store. |
| Uncontrolled choice of quantity | 9/1 | 10/0 | Local seeded generator and explicit quantity boundary tests. |

In the first case, both tests pass separately. When the writer orders the last
10 units before the reader checks the original stock, the reader observes the
writer's mutation. With a fixture, each test starts at 10 units regardless of order.

In the second case, ordering an unseeded random quantity from 1 to 12 sometimes
requests more than the available 10 units. The repaired random case draws from
1 to 10 with a local seed. Separate cases verify 1 and 10 succeed and 11 raises
`ValueError`, so coverage of the boundaries does not depend on the draw.

The [main suite](../evidence/07_flaky/main_suite_random_order.md) passed all
129 tests for each of the 10 random-order seeds. The demo files live outside
`tests/`, and pytest discovery is restricted to that directory. Explicit file
paths still let the runner collect the demonstrations.
