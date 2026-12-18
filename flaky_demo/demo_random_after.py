import random

import pytest

from bookstore.orders import Bookstore


def test_seeded_quantity_can_be_ordered():
    shop = Bookstore({"A": 10})
    quantity = random.Random(42).randint(1, 10)
    assert shop.place("O1", "A", quantity, 100) == quantity * 100 + 1000


@pytest.mark.parametrize("quantity", [1, 10])
def test_valid_quantity_boundaries(quantity):
    shop = Bookstore({"A": 10})
    assert shop.place("O1", "A", quantity, 100) == quantity * 100 + 1000


def test_above_stock_boundary_is_rejected():
    shop = Bookstore({"A": 10})
    with pytest.raises(ValueError):
        shop.place("O1", "A", 11, 100)
    assert shop.stock == {"A": 10}
    assert shop.orders == {}
