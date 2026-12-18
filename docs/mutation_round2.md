# Mutation experiment — round 2

The experiment used the corrected application at `bbaa679`. Each mutant was
applied on one source line in a temporary copy, and the unmodified baseline ran
first. The second round added M13–M18 and ran three suites: the two starter tests,
the original 117 tests selected by file, and all 129 tests. The runner sorts
failing test IDs, disables the cache and random-order plugins, and sets a
60-second timeout per suite. The round 1 replay matched all 24 CSV rows after
excluding runtime measurements.

```sh
python mutation/run_mutants.py --round 1
python mutation/run_mutants.py --round 2
```

| ID | Change | Starter | Expanded R1 | Expanded R2 |
| --- | --- | --- | --- | --- |
| M1 | Treat zero subtotal as invalid for discounts | Survived | Killed | Killed |
| M2 | Exclude the exact 10,000 premium threshold | Survived | Killed | Killed |
| M3 | Use OR for premium selection | Survived | Killed | Killed |
| M4 | Apply 10% at the upper premium tier | Survived | Killed | Killed |
| M5 | Exclude the exact 15,000 free-shipping threshold | Survived | Killed | Killed |
| M6 | Reverse the premium shipping condition | Killed | Killed | Killed |
| M7 | Charge 1,000 for express shipping | Survived | Killed | Killed |
| M8 | Add the discount to the subtotal | Survived | Killed | Killed |
| M9 | Use true division for the discount calculation | Survived | Killed | Killed |
| M10 | Reject an order for exactly the stock on hand | Survived | Killed | Killed |
| M11 | Allow a zero unit price | Survived | Killed | Killed |
| M12 | Add stock when placing an order | Killed | Killed | Killed |
| M13 | Forward `False` instead of the coupon flag | Survived | Survived | Killed |
| M14 | Forward `False` instead of the express flag | Survived | Survived | Killed |
| M15 | Subtract stock when cancelling | Survived | Killed | Killed |
| M16 | Reverse the shipping transition check | Survived | Killed | Killed |
| M17 | Lower the upper premium threshold to 9,999 | Survived | Killed | Killed |
| M18 | Charge 1,000 for premium shipping | Survived | Killed | Killed |

| Suite | Killed | Survived | Equivalent | Invalid | Timeout | Score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Starter | 2 | 16 | 0 | 0 | 0 | 11.1% |
| Expanded R1 | 16 | 2 | 0 | 0 | 0 | 88.9% |
| Expanded R2 | 18 | 0 | 0 | 0 | 0 | 100.0% |

The denominator is killed plus surviving non-equivalent mutants. The
[full results](../mutation/results_round2.md) give the exact changes and all
failing test IDs, and the [CSV](../mutation/results_round2.csv) records each run.

## Coupon and express forwarding

M13 fails `test_place_forwards_coupon` and `test_place_forwards_coupon_and_express`.
M14 fails `test_place_forwards_express` and `test_place_forwards_coupon_and_express`.
The same pairs fail when mutmut passes `None` for the corresponding flag rather
than `False`. Each targeted test checks the returned total and the stored total
for a non-premium order.

[mutmut](../evidence/04_mutation/mutmut_round2.md) improved from 99 to 101 kills
out of 122. The remaining 21 mutants change exception messages. The requirements
specify exception types, so these mutants remain recorded as survivors.

## Coverage and fault detection

The [round 1 full suite](coverage_analysis.md) and
[round 2 full suite](../evidence/03_coverage/C3_week3.txt) both cover all
50 statements and 26 branches. On the same 18 mutants, the mutation score
improved from 88.9% to 100.0%. The round 1 placement test could exercise the
forwarding line with premium enabled and still miss a lost coupon or express
flag. The round 2 assertions expose the changed totals for non-premium orders.
