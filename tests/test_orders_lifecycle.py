"""Order lifecycle tests (requirements O3, O4).

One test per row of the state-transition table (docs/test_design.md §4).
States: NONE (unknown ID), PLACED, SHIPPED, CANCELLED.
Events: ship, cancel.
"""
import pytest

from conftest import snapshot


@pytest.fixture
def placed(shop):
    """Store with order 'O1' (3 x 'A') in PLACED state; stock A = 7."""
    shop.place("O1", "A", 3, 1000)
    return shop


@pytest.fixture
def shipped(placed):
    placed.ship("O1")
    return placed


@pytest.fixture
def cancelled(placed):
    placed.cancel("O1")
    return placed


# ---------------------------------------------------------------------------
# Valid transitions
# ---------------------------------------------------------------------------
@pytest.mark.req("O3")
def test_T1_placed_ship_becomes_shipped_stock_unchanged(placed):
    placed.ship("O1")
    assert placed.orders["O1"]["status"] == "SHIPPED"
    assert placed.stock["A"] == 7


@pytest.mark.req("O3")
def test_T2_placed_cancel_becomes_cancelled_stock_restored(placed):
    placed.cancel("O1")
    assert placed.orders["O1"]["status"] == "CANCELLED"
    assert placed.stock["A"] == 10


@pytest.mark.req("O3")
def test_transitions_keep_stored_total(placed):
    total = placed.orders["O1"]["total"]
    placed.ship("O1")
    assert placed.orders["O1"]["total"] == total


# ---------------------------------------------------------------------------
# Invalid transitions from terminal states
# ---------------------------------------------------------------------------
@pytest.mark.req("O3", "O4")
def test_T3_shipped_ship_rejected(shipped):
    before = snapshot(shipped)
    with pytest.raises(ValueError):
        shipped.ship("O1")
    assert snapshot(shipped) == before


@pytest.mark.req("O3", "O4")
def test_T4_shipped_cancel_rejected(shipped):
    before = snapshot(shipped)
    with pytest.raises(ValueError):
        shipped.cancel("O1")
    assert snapshot(shipped) == before
    assert shipped.orders["O1"]["status"] == "SHIPPED"
    assert shipped.stock["A"] == 7


@pytest.mark.req("O3", "O4")
def test_T5_cancelled_ship_rejected(cancelled):
    before = snapshot(cancelled)
    with pytest.raises(ValueError):
        cancelled.ship("O1")
    assert snapshot(cancelled) == before


@pytest.mark.req("O3", "O4")
def test_T6_cancelled_cancel_rejected_stock_restored_once(cancelled):
    before = snapshot(cancelled)
    with pytest.raises(ValueError):
        cancelled.cancel("O1")
    assert snapshot(cancelled) == before
    assert cancelled.stock["A"] == 10   # restored exactly once, not 13


# ---------------------------------------------------------------------------
# Unknown order IDs
# ---------------------------------------------------------------------------
@pytest.mark.req("O4")
@pytest.mark.parametrize("event", ["ship", "cancel"])
def test_T7_unknown_order_raises_key_error(placed, event):
    before = snapshot(placed)
    with pytest.raises(KeyError):
        getattr(placed, event)("UNKNOWN")
    assert snapshot(placed) == before


@pytest.mark.req("O4")
@pytest.mark.parametrize("event", ["ship", "cancel"])
def test_T7_empty_store_unknown_order_raises_key_error(shop, event):
    with pytest.raises(KeyError):
        getattr(shop, event)("O1")


# ---------------------------------------------------------------------------
# Terminal-state order IDs stay reserved
# ---------------------------------------------------------------------------
@pytest.mark.req("O1", "O4")
@pytest.mark.parametrize("state_fixture", ["placed", "shipped", "cancelled"])
def test_T8_order_id_cannot_be_reused_in_any_state(request, state_fixture):
    store = request.getfixturevalue(state_fixture)
    before = snapshot(store)
    with pytest.raises(ValueError):
        store.place("O1", "A", 1, 100)
    assert snapshot(store) == before


# ---------------------------------------------------------------------------
# Multiple orders on the same SKU
# ---------------------------------------------------------------------------
@pytest.mark.req("O3")
def test_cancel_restores_only_its_own_quantity(shop):
    shop.place("O1", "A", 3, 100)
    shop.place("O2", "A", 4, 100)
    assert shop.stock["A"] == 3
    shop.cancel("O1")
    assert shop.stock["A"] == 6
    assert shop.orders["O2"]["status"] == "PLACED"


@pytest.mark.req("O3")
def test_cancelled_stock_can_be_ordered_again(shop):
    shop.place("O1", "A", 10, 100)
    shop.cancel("O1")
    shop.place("O2", "A", 10, 100)
    assert shop.stock["A"] == 0


@pytest.mark.req("O3", "O4")
def test_shipping_one_order_does_not_affect_another(shop):
    shop.place("O1", "A", 1, 100)
    shop.place("O2", "A", 1, 100)
    shop.ship("O1")
    shop.cancel("O2")
    assert shop.orders["O1"]["status"] == "SHIPPED"
    assert shop.orders["O2"]["status"] == "CANCELLED"
    assert shop.stock["A"] == 9
