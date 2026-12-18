# mutmut cross-check — round 2

Both rounds used mutmut 3.10.0 and selected storefront source via
`source_paths = ["bookstore/"]`. Round 2 ran against the full 129-test suite
on Python 3.12 under WSL.

| Round | Total | Killed | Survived | No tests | Timeout | Suspicious | Skipped | Check errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 122 | 99 | 23 | 0 | 0 | 0 | 0 | 0 |
| 2 | 122 | 101 | 21 | 0 | 0 | 0 | 0 | 0 |

| Mutant in `Bookstore.place` | Change | Round 1 | Round 2 | Failing targeted tests |
| --- | --- | --- | --- | --- |
| `place__mutmut_25` | Forward `None` in place of `coupon` | Survived | Killed | `test_place_forwards_coupon`, `test_place_forwards_coupon_and_express` |
| `place__mutmut_26` | Forward `None` in place of `express` | Survived | Killed | `test_place_forwards_express`, `test_place_forwards_coupon_and_express` |

The [round 1 status list](mutmut_all_results.txt) and the
[round 2 status list](mutmut_round2_all_results.txt) have the same mutant names.
Those two entries were the only status changes. The
[targeted replay](mutmut_round2_forwarding.txt) shows the actual mutmut diffs
and failing tests from a temporary copy. The 21 remaining mutants change
exception-message text. The requirements specify exception types, so the suite
does not assert the messages, and the report classifies them as survived.

The [run tail](mutmut_round2_run_tail.txt) and
[survivor list](mutmut_round2_survivors.txt) capture the tool output.
Afterward, `python -m pytest -q` still collected just the 129 real tests with
`mutants/` present, and all passed. [Collection evidence](mutmut_round2_collection.txt)
