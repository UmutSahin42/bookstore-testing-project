# Phase B – Coverage measurement

Tool: coverage.py 7.18.0 via pytest-cov 7.1.0, Python 3.12.3, branch measurement on (`--cov-branch`).
Statement and branch coverage are calculated **separately** from the counts in each
`coverage.xml` (`lines-covered / lines-valid` and `branches-covered / branches-valid`).
The terminal "Cover" column is the combined figure `(covered statements + covered branch
outcomes) / (statements + branch outcomes)` and is neither metric on its own.

Command (one line):

```
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

## Results

| Run | Code | Suite | Tests | Statement coverage | Branch coverage | Combined ("Cover") | Evidence |
|---|---|---|---|---|---|---|---|
| C0 | original (`eb887ca`) | starter | 2 passed | 30 / 50 = **60.0 %** | 11 / 26 = **42.3 %** | 41 / 76 = 53.9 % | `evidence/01_baseline/` |
| C1 | corrected (`a9b5922`) | starter | 2 passed | 30 / 50 = **60.0 %** | 11 / 26 = **42.3 %** | 41 / 76 = 53.9 % | `evidence/03_coverage/C1_*` |
| C2 | corrected (`a9b5922`) | expanded | 117 passed | 50 / 50 = **100 %** | 26 / 26 = **100 %** | 76 / 76 = 100 % | `evidence/03_coverage/C2_*`, HTML in `C2_html/` |

Per file:

| Run | `pricing.py` statements | `pricing.py` branches | `orders.py` statements | `orders.py` branches |
|---|---|---|---|---|
| C0 / C1 | 15 / 23 | 8 / 16 | 15 / 27 | 3 / 10 |
| C2 | 23 / 23 | 16 / 16 | 27 / 27 | 10 / 10 |

C0 and C1 are identical because the three corrections changed operators only, not the
number of statements or branch points.

## Statements and branch outcomes missed by the starter suite, and the tests that now cover them

The starter suite misses 20 statements and 15 branch outcomes. Every miss is a
`raise` or `return` reached only through a condition the two starter tests never make
true (or, for `ship`/`cancel`, a method never called).

| File:line (corrected code) | Missed in C0/C1 | Partition / transition | Covered in C2 by |
|---|---|---|---|
| pricing.py:3 | `raise` (2→3 branch) | negative subtotal (EP-D1) | `test_discount_negative_subtotal_raises` |
| pricing.py:5 | `return 15` (4→5) | premium, ≥ 10,000 | `test_discount_complete_decision_table[DR1, DR2]` |
| pricing.py:7 | `return 10` (6→7) | premium, < 10,000 | `…[DR5, DR6]` |
| pricing.py:9 | `return 5` (8→9) | non-premium, coupon | `…[DR3, DR7]` |
| pricing.py:15 | `raise` (14→15) | negative subtotal (EP-S1) | `test_shipping_negative_subtotal_raises` |
| pricing.py:17 | `return 0` (16→17) | ≥ 15,000 | `test_shipping_complete_decision_table[SR1–SR4]` |
| pricing.py:19 | `return 500` (18→19) | premium, < 15,000 | `…[SR5, SR6]` |
| pricing.py:21 | `return 1500` (20→21) | non-premium express | `…[SR7]` |
| orders.py:11 | `raise` (10→11) | duplicate order ID | `test_place_duplicate_order_id_rejected`, `test_T8_*` |
| orders.py:13 | `raise` (12→13) | unknown SKU, quantity ≤ 0, price ≤ 0 | `test_place_unknown_sku_rejected`, `test_place_non_positive_*` |
| orders.py:15 | `raise` (14→15) | quantity > stock | `test_place_insufficient_stock_rejected` |
| orders.py:23–26 | whole `ship` (24→25, 24→26) | T1, T3, T5, T7 | `test_T1_*`, `test_T3_*`, `test_T5_*`, `test_T7_*` |
| orders.py:29–33 | whole `cancel` (30→31, 30→32) | T2, T4, T6, T7 | `test_T2_*`, `test_T4_*`, `test_T6_*`, `test_T7_*` |

No coverage-only "targeted" tests were needed: the design-derived suite (decision tables
and state-transition table) already reaches every statement and branch outcome. This is
expected, because each rule of a complete decision table forces a different `return`.

## Remaining gaps (what 100 % does not measure)

* **Boundary values.** Branch coverage of `pricing.py:4` is satisfied by subtotals 9,999 and
  20,000; it does not require the on-point value 10,000. D1 (`>` instead of `>=`) is
  invisible to coverage and was found only by boundary value analysis.
* **Executed is not checked.** In C0 the starter suite *executed* the defective lines
  `pricing.py:4` (D1) and `orders.py:14` (D2) and still passed: covered lines with no
  assertion on the boundary reveal nothing.
* **Conditions inside one decision.** `orders.py:12` combines three conditions with `or`.
  Branch coverage needs only one true condition; each condition is exercised separately by
  dedicated tests (unknown SKU, quantity 0/−1/−5, price 0/−1/−2000), which coverage.py
  does not report (it does not measure condition or MC/DC coverage).
* **Missing code.** Coverage cannot detect a check that is absent. D3 was a guard that
  tested one terminal state instead of two; it is found by the state-transition row T4, not
  by any coverage figure.
* Out-of-scope input types (brief §4) are not tested and are not a coverage gap.

Mutation testing (Phase B, mutation experiment) is used to measure what the 100 % figure
cannot: whether the assertions actually detect small faults on the covered lines.
