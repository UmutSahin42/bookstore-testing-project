"""Reference rules shared by the stateful and consistency tests."""

import pytest


def expected_rate(subtotal, premium, coupon):
    if premium:
        return 15 if subtotal >= 10000 else 10
    return 5 if coupon else 0


def expected_shipping(subtotal, premium, express):
    if subtotal >= 15000:
        return 0
    return {(True, True): 500, (True, False): 500,
            (False, True): 1500, (False, False): 1000}[premium, express]


def expected_total(subtotal, premium, coupon, express):
    discount = subtotal * expected_rate(subtotal, premium, coupon) // 100
    return subtotal - discount + expected_shipping(subtotal, premium, express)


class OrderModel:
    """Predict outcomes from the requirements before observing the store."""

    def __init__(self, initial_stock):
        self.initial_stock = dict(initial_stock)
        self.stock = dict(initial_stock)
        self.orders = {}

    def place(self, shop, order_id, sku, quantity, unit_price, premium, coupon, express):
        args = (order_id, sku, quantity, unit_price, premium, coupon, express)
        if not (
            order_id not in self.orders
            and sku in self.stock
            and 0 < quantity <= self.stock[sku]
            and unit_price > 0
        ):
            self._assert_rejected(shop, ValueError, shop.place, *args)
            return "ValueError"

        total = expected_total(quantity * unit_price, premium, coupon, express)
        self.stock[sku] -= quantity
        self.orders[order_id] = {
            "sku": sku, "quantity": quantity, "total": total, "status": "PLACED",
        }
        assert shop.place(*args) == total
        self._assert_step(shop, order_id)
        return "success"

    def transition(self, shop, operation, order_id):
        call = getattr(shop, operation)
        if order_id not in self.orders:
            self._assert_rejected(shop, KeyError, call, order_id)
            return "KeyError"
        order = self.orders[order_id]
        if order["status"] != "PLACED":
            self._assert_rejected(shop, ValueError, call, order_id)
            return "ValueError"

        if operation == "cancel":
            order["status"] = "CANCELLED"
            self.stock[order["sku"]] += order["quantity"]
        else:
            order["status"] = "SHIPPED"
        call(order_id)
        self._assert_step(shop, order_id)
        return "success"

    def _assert_rejected(self, shop, error, call, *args):
        stock_before = shop.stock.copy()
        orders_before = {order_id: order.copy() for order_id, order in shop.orders.items()}
        with pytest.raises(error):
            call(*args)
        assert shop.stock == stock_before == self.stock
        assert shop.orders == orders_before

    def _assert_step(self, shop, order_id):
        assert shop.stock == self.stock
        assert len(shop.orders) == len(self.orders)
        assert shop.orders[order_id] == self.orders[order_id]

    def assert_invariants(self, shop):
        assert shop.orders == self.orders
        remaining_and_committed = shop.stock.copy()
        assert all(quantity >= 0 for quantity in remaining_and_committed.values())
        for order in shop.orders.values():
            if order["status"] in {"PLACED", "SHIPPED"}:
                remaining_and_committed[order["sku"]] += order["quantity"]
        assert remaining_and_committed == self.initial_stock
