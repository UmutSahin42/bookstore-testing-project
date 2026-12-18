from collections import Counter
import random
from time import perf_counter

import pytest

from bookstore.orders import Bookstore
from order_model import OrderModel


PLACE_CASES = (
    "valid", "valid", "valid", "unknown_sku", "zero_quantity",
    "negative_quantity", "excess_stock", "zero_price", "negative_price", "duplicate",
)


def place_order(rng, shop, model, index):
    case = rng.choice(PLACE_CASES) if model.orders else "valid"
    available = [sku for sku, stock in model.stock.items() if stock > 0]
    if case == "valid" and not available:
        case = "out_of_stock"
    sku = rng.choice(available) if available else "A"
    quantity = rng.randint(1, min(model.stock[sku], 5)) if available else 1
    unit_price = rng.randint(1, 8000)
    order_id = f"O{index}"
    if case == "unknown_sku":
        sku = "unknown"
    elif case == "zero_quantity":
        quantity = 0
    elif case == "negative_quantity":
        quantity = -1
    elif case == "excess_stock":
        quantity = model.stock[sku] + 1
    elif case == "zero_price":
        unit_price = 0
    elif case == "negative_price":
        unit_price = -1
    elif case == "duplicate":
        order_id = rng.choice(tuple(model.orders))
    flags = tuple(rng.choice((False, True)) for _ in range(3))
    outcome = model.place(shop, order_id, sku, quantity, unit_price, *flags)
    return f"place/{case}", outcome


def transition_order(rng, shop, model, operation):
    target = rng.choice(("placed", "known", "unknown"))
    if target == "placed":
        candidates = [key for key, order in model.orders.items() if order["status"] == "PLACED"]
    elif target == "known":
        candidates = tuple(model.orders)
    else:
        candidates = ()
    order_id = rng.choice(candidates) if candidates else "never-placed"
    return operation, model.transition(shop, operation, order_id)


@pytest.mark.load
@pytest.mark.req("O1", "O2", "O3", "O4", "P4")
def test_seeded_10000_operation_consistency():
    rng = random.Random(2026)
    initial = {"A": 500, "B": 200, "C": 0}
    shop = Bookstore(initial)
    model = OrderModel(initial)
    mix = Counter()
    operations = 10000

    started = perf_counter()
    for index in range(1, operations + 1):
        operation = rng.choice(("place", "place", "ship", "cancel")) if model.orders else "place"
        if operation == "place":
            result = place_order(rng, shop, model, index)
        else:
            result = transition_order(rng, shop, model, operation)
        mix[result] += 1
        if index % 1000 == 0 or index == operations:
            model.assert_invariants(shop)
    elapsed = perf_counter() - started

    print(f"{operations} operations in {elapsed:.3f} s ({operations / elapsed:,.1f} operations/s)")
    for (operation, outcome), count in sorted(mix.items()):
        print(f"{operation} {outcome}: {count}")
