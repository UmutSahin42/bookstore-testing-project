"""Order placement tests (requirements O1, O2).

Derived from equivalence partitions / boundary values of quantity, unit price
and stock (docs/test_design.md §1). Every invalid case also checks that
inventory and orders are left unchanged.
"""
import pytest

from bookstore.orders import Bookstore
from conftest import snapshot


# ---------------------------------------------------------------------------
# O2 - successful placement
# ---------------------------------------------------------------------------
@pytest.mark.req("O2")
def test_place_valid_order_updates_stock_total_and_status(shop):
    total = shop.place("O1", "A", 3, 2000)
    assert total == 6000 + 1000
    assert shop.stock["A"] == 7
    assert shop.orders["O1"] == {"sku": "A", "quantity": 3, "total": 7000, "status": "PLACED"}


@pytest.mark.req("O2", "P4")
def test_place_stores_total_calculated_with_flags(shop):
    # 5 x 2000 = 10,000 premium -> 15% discount (1,500) + premium shipping 500
    total = shop.place("O1", "A", 5, 2000, premium=True, coupon=True, express=True)
    assert total == 9000
    assert shop.orders["O1"]["total"] == 9000


@pytest.mark.req("O2")
def test_place_does_not_affect_other_skus(shop):
    shop.place("O1", "A", 2, 100)
    assert shop.stock == {"A": 8, "B": 1, "Z": 0}


@pytest.mark.req("O2")
def test_constructor_copies_initial_stock():
    initial = {"A": 5}
    store = Bookstore(initial)
    store.place("O1", "A", 2, 100)
    assert initial == {"A": 5}


# ---------------------------------------------------------------------------
# O1 - quantity vs. stock boundaries
# ---------------------------------------------------------------------------
@pytest.mark.req("O1", "O2")
@pytest.mark.parametrize("quantity, remaining", [(1, 9), (9, 1), (10, 0)])
def test_place_quantity_within_stock(shop, quantity, remaining):
    # 10 == available stock: "Ordering exactly the available stock is permitted."
    shop.place("O1", "A", quantity, 100)
    assert shop.stock["A"] == remaining
    assert shop.orders["O1"]["status"] == "PLACED"


@pytest.mark.req("O1", "O2")
def test_place_exactly_last_unit(shop):
    shop.place("O1", "B", 1, 100)
    assert shop.stock["B"] == 0


@pytest.mark.req("O1")
@pytest.mark.parametrize("sku, quantity", [("A", 11), ("A", 100), ("B", 2), ("Z", 1)])
def test_place_insufficient_stock_rejected(shop, sku, quantity):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", sku, quantity, 100)
    assert snapshot(shop) == before


# ---------------------------------------------------------------------------
# O1 - invalid quantity / unit price / SKU / duplicate ID
# ---------------------------------------------------------------------------
@pytest.mark.req("O1")
@pytest.mark.parametrize("quantity", [0, -1, -5])
def test_place_non_positive_quantity_rejected(shop, quantity):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "A", quantity, 100)
    assert snapshot(shop) == before


@pytest.mark.req("O1")
@pytest.mark.parametrize("unit_price", [0, -1, -2000])
def test_place_non_positive_unit_price_rejected(shop, unit_price):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "A", 1, unit_price)
    assert snapshot(shop) == before


@pytest.mark.req("O1", "O2")
def test_place_minimum_valid_unit_price(shop):
    assert shop.place("O1", "A", 1, 1) == 1 + 1000


@pytest.mark.req("O1")
def test_place_unknown_sku_rejected(shop):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "NOPE", 1, 100)
    assert snapshot(shop) == before


@pytest.mark.req("O1")
def test_place_duplicate_order_id_rejected(shop):
    shop.place("O1", "A", 2, 100)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "A", 1, 100)
    assert snapshot(shop) == before


@pytest.mark.req("O1")
def test_place_duplicate_id_rejected_even_for_other_sku(shop):
    shop.place("O1", "A", 2, 100)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "B", 1, 100)
    assert snapshot(shop) == before


@pytest.mark.req("O1", "O2")
def test_failed_order_does_not_block_later_valid_order(shop):
    with pytest.raises(ValueError):
        shop.place("O1", "A", 0, 100)
    shop.place("O1", "A", 1, 100)
    assert shop.orders["O1"]["status"] == "PLACED"
