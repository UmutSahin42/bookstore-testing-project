import pytest
from hypothesis import given, settings, strategies as st
from hypothesis.stateful import RuleBasedStateMachine, invariant, rule

from bookstore.orders import Bookstore
from bookstore.pricing import discount_rate, order_total, shipping_fee
from order_model import OrderModel, expected_rate, expected_shipping, expected_total


subtotal = st.integers(min_value=0, max_value=10**7)
flag = st.booleans()


@pytest.mark.req("P2")
@settings(derandomize=True, max_examples=200, deadline=None)
@given(subtotal, flag, flag)
def test_discount_rate_matches_requirements(amount, premium, coupon):
    assert discount_rate(amount, premium, coupon) == expected_rate(amount, premium, coupon)


@pytest.mark.req("P3")
@settings(derandomize=True, max_examples=200, deadline=None)
@given(subtotal, flag, flag)
def test_shipping_fee_matches_requirements(amount, premium, express):
    assert shipping_fee(amount, premium, express) == expected_shipping(amount, premium, express)


@pytest.mark.req("P4")
@settings(derandomize=True, max_examples=200, deadline=None)
@given(subtotal, flag, flag, flag)
def test_order_total_matches_integer_formula(amount, premium, coupon, express):
    result = order_total(amount, premium, coupon, express)
    assert type(result) is int
    assert result == expected_total(amount, premium, coupon, express)


@pytest.mark.req("P2", "P4")
@settings(derandomize=True, max_examples=200, deadline=None)
@given(subtotal, flag, flag, flag)
def test_order_total_is_bounded(amount, premium, coupon, express):
    result = order_total(amount, premium, coupon, express)
    assert 0 <= result <= amount + shipping_fee(amount, premium, express)


@pytest.mark.req("P1")
@settings(derandomize=True, max_examples=200, deadline=None)
@given(st.integers(min_value=-10**7, max_value=-1), flag, flag, flag)
def test_negative_subtotals_raise_value_error(amount, premium, coupon, express):
    with pytest.raises(ValueError):
        discount_rate(amount, premium, coupon)
    with pytest.raises(ValueError):
        shipping_fee(amount, premium, express)
    with pytest.raises(ValueError):
        order_total(amount, premium, coupon, express)


order_ids = st.sampled_from(("O1", "O2", "O3", "O4"))


class BookstoreMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        stock = {"A": 10, "B": 4, "C": 0}
        self.shop = Bookstore(stock)
        self.model = OrderModel(stock)

    @rule(
        order_id=order_ids,
        sku=st.sampled_from(("A", "B", "C", "unknown")),
        quantity=st.integers(min_value=-2, max_value=12),
        unit_price=st.integers(min_value=-1, max_value=3000),
        premium=flag,
        coupon=flag,
        express=flag,
    )
    def place(self, order_id, sku, quantity, unit_price, premium, coupon, express):
        self.model.place(self.shop, order_id, sku, quantity, unit_price, premium, coupon, express)

    @rule(order_id=order_ids)
    def ship(self, order_id):
        self.model.transition(self.shop, "ship", order_id)

    @rule(order_id=order_ids)
    def cancel(self, order_id):
        self.model.transition(self.shop, "cancel", order_id)

    @invariant()
    def stock_and_orders_agree_with_model(self):
        self.model.assert_invariants(self.shop)


TestBookstoreMachine = pytest.mark.req("O1", "O2", "O3", "O4", "P4")(
    BookstoreMachine.TestCase
)
TestBookstoreMachine.settings = settings(
    derandomize=True, max_examples=200, deadline=None, stateful_step_count=50,
)
