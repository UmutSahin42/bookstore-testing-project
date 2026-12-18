"""Discount rate tests (requirements P1, P2).

Derived from:
  * equivalence partitions / boundary values of the subtotal (docs/test_design.md §1)
  * the complete and reduced discount decision tables (docs/test_design.md §2)
"""
import pytest

from bookstore.pricing import discount_rate


# ---------------------------------------------------------------------------
# P1 - negative subtotal is invalid, zero is valid
# ---------------------------------------------------------------------------
@pytest.mark.req("P1")
@pytest.mark.parametrize("subtotal", [-1, -10000])
@pytest.mark.parametrize("premium, coupon",
                         [(False, False), (False, True), (True, False), (True, True)])
def test_discount_negative_subtotal_raises(subtotal, premium, coupon):
    # EP: invalid partition subtotal < 0 ; BVA: -1 is the value just below 0
    with pytest.raises(ValueError):
        discount_rate(subtotal, premium, coupon)


@pytest.mark.req("P1", "P2")
@pytest.mark.parametrize("premium, coupon, expected",
                         [(False, False, 0), (False, True, 5), (True, False, 10), (True, True, 10)])
def test_discount_zero_subtotal_is_valid(premium, coupon, expected):
    # BVA: 0 is the lowest valid subtotal
    assert discount_rate(0, premium, coupon) == expected


# ---------------------------------------------------------------------------
# P2 - complete decision table (2^3 = 8 rules)
#   C1: subtotal >= 10000   C2: premium   C3: coupon
# ---------------------------------------------------------------------------
COMPLETE_DISCOUNT_TABLE = [
    # rule, C1 subtotal, C2 premium, C3 coupon, expected %
    ("DR1", 10000, True,  True,  15),
    ("DR2", 10000, True,  False, 15),
    ("DR3", 10000, False, True,  5),
    ("DR4", 10000, False, False, 0),
    ("DR5", 9999,  True,  True,  10),
    ("DR6", 9999,  True,  False, 10),
    ("DR7", 9999,  False, True,  5),
    ("DR8", 9999,  False, False, 0),
]


@pytest.mark.req("P2")
@pytest.mark.parametrize("rule, subtotal, premium, coupon, expected", COMPLETE_DISCOUNT_TABLE,
                         ids=[r[0] for r in COMPLETE_DISCOUNT_TABLE])
def test_discount_complete_decision_table(rule, subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# ---------------------------------------------------------------------------
# P2 - boundary value analysis around the 10,000 cent premium threshold
# ---------------------------------------------------------------------------
@pytest.mark.req("P2")
@pytest.mark.parametrize("subtotal, expected", [
    (1, 10),       # smallest positive subtotal
    (9999, 10),    # just below threshold
    (10000, 15),   # exactly on threshold ("at least 10,000")
    (10001, 15),   # just above threshold
    (1000000, 15), # large value in the upper partition
])
def test_premium_discount_threshold_boundaries(subtotal, expected):
    assert discount_rate(subtotal, True, False) == expected


@pytest.mark.req("P2")
@pytest.mark.parametrize("subtotal", [0, 9999, 10000, 10001, 20000])
def test_non_premium_rate_independent_of_threshold(subtotal):
    # The 10,000 threshold only matters for premium customers.
    assert discount_rate(subtotal, False, True) == 5
    assert discount_rate(subtotal, False, False) == 0


@pytest.mark.req("P2")
@pytest.mark.parametrize("subtotal, expected", [(9999, 10), (10000, 15)])
def test_premium_and_coupon_do_not_stack(subtotal, expected):
    # Premium takes precedence; the 5% coupon is never added on top.
    assert discount_rate(subtotal, True, True) == expected
    assert discount_rate(subtotal, True, True) == discount_rate(subtotal, True, False)
