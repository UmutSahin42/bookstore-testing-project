"""Shipping fee tests (requirements P1, P3).

Derived from the shipping equivalence partitions / boundary values and the
complete and reduced shipping decision tables (docs/test_design.md §1, §3).
"""
import pytest

from bookstore.pricing import shipping_fee


@pytest.mark.req("P1")
@pytest.mark.parametrize("subtotal", [-1, -15000])
@pytest.mark.parametrize("premium, express",
                         [(False, False), (False, True), (True, False), (True, True)])
def test_shipping_negative_subtotal_raises(subtotal, premium, express):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, premium, express)


@pytest.mark.req("P1", "P3")
@pytest.mark.parametrize("premium, express, expected",
                         [(False, False, 1000), (False, True, 1500), (True, False, 500), (True, True, 500)])
def test_shipping_zero_subtotal_is_valid(premium, express, expected):
    assert shipping_fee(0, premium, express) == expected


# ---------------------------------------------------------------------------
# P3 - complete decision table (2^3 = 8 rules)
#   C1: subtotal >= 15000   C2: premium   C3: express
# ---------------------------------------------------------------------------
COMPLETE_SHIPPING_TABLE = [
    ("SR1", 15000, True,  True,  0),
    ("SR2", 15000, True,  False, 0),
    ("SR3", 15000, False, True,  0),
    ("SR4", 15000, False, False, 0),
    ("SR5", 14999, True,  True,  500),
    ("SR6", 14999, True,  False, 500),
    ("SR7", 14999, False, True,  1500),
    ("SR8", 14999, False, False, 1000),
]


@pytest.mark.req("P3")
@pytest.mark.parametrize("rule, subtotal, premium, express, expected", COMPLETE_SHIPPING_TABLE,
                         ids=[r[0] for r in COMPLETE_SHIPPING_TABLE])
def test_shipping_complete_decision_table(rule, subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


@pytest.mark.req("P3")
@pytest.mark.parametrize("subtotal, expected", [
    (1, 1000),
    (14999, 1000),   # just below free-shipping threshold
    (15000, 0),      # exactly on threshold ("at least 15,000")
    (15001, 0),      # just above
])
def test_free_shipping_threshold_boundaries(subtotal, expected):
    assert shipping_fee(subtotal, False, False) == expected


@pytest.mark.req("P3")
@pytest.mark.parametrize("subtotal", [14999, 15000])
def test_premium_express_uses_premium_rate_or_free(subtotal):
    # Express surcharge applies to non-premium customers only.
    expected = 0 if subtotal >= 15000 else 500
    assert shipping_fee(subtotal, True, True) == expected
