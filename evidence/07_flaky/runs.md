# Flaky-test demo runs

| File | Pass | Fail |
| --- | ---: | ---: |
| `demo_shared_state_before.py` | 8 | 2 |
| `demo_shared_state_after.py` | 10 | 0 |
| `demo_random_before.py` | 9 | 1 |
| `demo_random_after.py` | 10 | 0 |

## `demo_shared_state_before.py`

| Run | Order seed | Outcome | Failing test |
| ---: | --- | --- | --- |
| 1 | 1 | pass | — |
| 2 | 2 | pass | — |
| 3 | 3 | pass | — |
| 4 | 4 | pass | — |
| 5 | 5 | fail | `flaky_demo.demo_shared_state_before::test_initial_stock_is_full` |
| 6 | 6 | pass | — |
| 7 | 7 | pass | — |
| 8 | 8 | pass | — |
| 9 | 9 | fail | `flaky_demo.demo_shared_state_before::test_initial_stock_is_full` |
| 10 | 10 | pass | — |

## `demo_shared_state_after.py`

| Run | Order seed | Outcome | Failing test |
| ---: | --- | --- | --- |
| 1 | 1 | pass | — |
| 2 | 2 | pass | — |
| 3 | 3 | pass | — |
| 4 | 4 | pass | — |
| 5 | 5 | pass | — |
| 6 | 6 | pass | — |
| 7 | 7 | pass | — |
| 8 | 8 | pass | — |
| 9 | 9 | pass | — |
| 10 | 10 | pass | — |

## `demo_random_before.py`

| Run | Order seed | Outcome | Failing test |
| ---: | --- | --- | --- |
| 1 | — | pass | — |
| 2 | — | pass | — |
| 3 | — | pass | — |
| 4 | — | pass | — |
| 5 | — | pass | — |
| 6 | — | fail | `flaky_demo.demo_random_before::test_random_quantity_can_be_ordered` |
| 7 | — | pass | — |
| 8 | — | pass | — |
| 9 | — | pass | — |
| 10 | — | pass | — |

## `demo_random_after.py`

| Run | Order seed | Outcome | Failing test |
| ---: | --- | --- | --- |
| 1 | — | pass | — |
| 2 | — | pass | — |
| 3 | — | pass | — |
| 4 | — | pass | — |
| 5 | — | pass | — |
| 6 | — | pass | — |
| 7 | — | pass | — |
| 8 | — | pass | — |
| 9 | — | pass | — |
| 10 | — | pass | — |
