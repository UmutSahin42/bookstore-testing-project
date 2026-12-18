import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({"A": 10})


def test_place_full_stock(shop):
    assert shop.place("O1", "A", 10, 100) == 2000


def test_initial_stock_is_full(shop):
    assert shop.stock["A"] == 10
