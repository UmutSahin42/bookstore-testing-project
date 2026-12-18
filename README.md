# Bookstore Testing Project

We tested a small Python bookstore application that handles discounts, shipping fees, inventory, and order state changes. This university team project grew from two starter tests into a 129-test suite with requirements-based tests, property-based tests, and repeatable experiments.

## What the tests found

- Boundary tests exposed an incorrect discount at the premium threshold and a rejected order when the requested quantity exactly matched the stock. A state-transition test caught a shipped order being cancellable.
- The final suite reached **100% statement coverage and 100% branch coverage** for the bookstore module. An earlier suite already had the same coverage, but missed two mutations that dropped the coupon or express-shipping flag. Targeted tests raised the score on the same 18 manual mutants from **16/18 to 18/18**. The starter suite caught 2/18.
- Hypothesis tests checked pricing against an independent reference model and exercised order state changes. A seeded run checked consistency over 10,000 operations. The separate flaky-test demo reproduced failures caused by shared state and unseeded randomness, then showed how to stabilize each test.

## My contribution

**Umut Şahin** · I ran and analyzed both mutation rounds, cross-checked the results with `mutmut`, and added targeted tests for the two missed flags. I also worked on the Hypothesis tests, the seeded load and consistency check, and the flaky-test investigation.

## Run locally

From the repository root, with Python 3.11–3.13:

```sh
python -m pip install -r requirements.txt
python -m pytest -q --cov=bookstore --cov-branch --cov-report=term-missing
python mutation/run_mutants.py --round 2
```

GitHub Actions runs the suite on all three Python versions. The mutation runner tests each change in a temporary copy and writes the results under `mutation/`.

- [Test design](docs/test_design.md) and [requirements traceability](docs/traceability.md)
- [Mutation results](docs/mutation_round2.md) and [raw run data](mutation/results_round2.csv)
- [Property and load tests](docs/property_and_load_tests.md) and [flaky-test investigation](docs/flaky_investigation.md)
