import random

from bookstore.orders import Bookstore


def test_random_quantity_can_be_ordered():
    shop = Bookstore({"A": 10})
    quantity = random.randint(1, 12)
    assert shop.place("O1", "A", quantity, 100) == quantity * 100 + 1000
