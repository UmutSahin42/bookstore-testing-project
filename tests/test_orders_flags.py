import pytest


@pytest.mark.req("O2", "P2", "P4")
def test_place_forwards_coupon(shop):
    # 5,000 - 250 coupon discount + 1,000 standard shipping.
    assert shop.place("coupon", "A", 1, 5000, coupon=True) == 5750
    assert shop.orders["coupon"]["total"] == 5750


@pytest.mark.req("O2", "P3", "P4")
def test_place_forwards_express(shop):
    # 5,000 + 1,500 express shipping.
    assert shop.place("express", "A", 1, 5000, express=True) == 6500
    assert shop.orders["express"]["total"] == 6500


@pytest.mark.req("O2", "P2", "P3", "P4")
def test_place_forwards_coupon_and_express(shop):
    # 5,000 - 250 coupon discount + 1,500 express shipping.
    assert shop.place("both", "A", 1, 5000, coupon=True, express=True) == 6250
    assert shop.orders["both"]["total"] == 6250


@pytest.mark.req("O2", "P2", "P3", "P4")
def test_place_forwards_premium(shop):
    # 5,000 - 500 premium discount + 500 premium shipping.
    assert shop.place("premium", "A", 1, 5000, premium=True) == 5000
    assert shop.orders["premium"]["total"] == 5000


@pytest.mark.req("O2", "P3", "P4")
def test_place_uses_original_subtotal_for_free_shipping(shop):
    # 3 x 5,000 reaches the free-shipping threshold, even for express.
    assert shop.place("free", "A", 3, 5000, express=True) == 15000
    assert shop.orders["free"]["total"] == 15000
