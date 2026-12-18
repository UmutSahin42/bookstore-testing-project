from bookstore.orders import Bookstore


SHOP = Bookstore({"A": 10})


def test_place_full_stock():
    assert SHOP.place("O1", "A", 10, 100) == 2000


def test_initial_stock_is_full():
    assert SHOP.stock["A"] == 10
