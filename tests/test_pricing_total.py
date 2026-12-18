"""Order total tests (requirements P1, P4).

total = subtotal - floor(subtotal * rate / 100) + shipping(original subtotal)
"""
import pytest

from bookstore.pricing import order_total


@pytest.mark.req("P1", "P4")
def test_total_negative_subtotal_raises():
    with pytest.raises(ValueError):
        order_total(-1, False, False, False)


@pytest.mark.req("P1", "P4")
@pytest.mark.parametrize("premium, coupon, express, expected", [
    (False, False, False, 1000),
    (False, False, True, 1500),
    (True, False, False, 500),
])
def test_total_zero_subtotal(premium, coupon, express, expected):
    assert order_total(0, premium, coupon, express) == expected


@pytest.mark.req("P4")
@pytest.mark.parametrize("subtotal, premium, coupon, express, expected", [
    # no discount, standard shipping
    (5000, False, False, False, 5000 + 1000),
    # non-premium express shipping
    (5000, False, False, True, 5000 + 1500),
    # coupon 5%: 5000 - 250 + 1000
    (5000, False, True, False, 5750),
    # premium below 10,000: 10% and premium shipping
    (9999, True, False, False, 9999 - 999 + 500),
    # premium at 10,000: 15% and premium shipping
    (10000, True, False, False, 10000 - 1500 + 500),
    # premium at free-shipping threshold
    (15000, True, False, False, 15000 - 2250),
    # non-premium coupon + express at free-shipping threshold
    (15000, False, True, True, 15000 - 750),
])
def test_total_formula(subtotal, premium, coupon, express, expected):
    assert order_total(subtotal, premium, coupon, express) == expected


@pytest.mark.req("P4")
@pytest.mark.parametrize("subtotal, premium, coupon, expected_discount", [
    (999, False, True, 49),    # 5% of 999 = 49.95 -> 49
    (9999, True, False, 999),  # 10% of 9999 = 999.9 -> 999
    (10001, True, False, 1500),  # 15% of 10001 = 1500.15 -> 1500
    (19, False, True, 0),      # 5% of 19 = 0.95 -> 0
])
def test_discount_amount_rounded_down(subtotal, premium, coupon, expected_discount):
    shipping = 0 if subtotal >= 15000 else (500 if premium else 1000)
    total = order_total(subtotal, premium, coupon, False)
    assert total == subtotal - expected_discount + shipping
    assert isinstance(total, int)


@pytest.mark.req("P4")
@pytest.mark.parametrize("subtotal, premium, coupon, expected", [
    # discounted value drops below 15,000 but shipping is still free
    (16000, True, False, 16000 - 2400),       # net 13,600
    (15000, False, True, 15000 - 750),        # net 14,250
])
def test_shipping_based_on_original_subtotal(subtotal, premium, coupon, expected):
    assert order_total(subtotal, premium, coupon, False) == expected
