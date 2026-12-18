"""Shared fixtures and helpers for the expanded test suite.

Every fixture returns a *fresh* object, so no test depends on state left
behind by another test (test independence / isolation).
"""
import copy

import pytest

from bookstore.orders import Bookstore


def pytest_configure(config):
    # Custom marker used for requirement traceability (see docs/traceability.md).
    config.addinivalue_line(
        "markers", "req(*ids): requirement IDs from the project brief verified by this test"
    )


@pytest.fixture
def shop():
    """A fresh store: SKU 'A' has 10 units, 'B' has 1 unit, 'Z' is out of stock."""
    return Bookstore({"A": 10, "B": 1, "Z": 0})


def snapshot(store):
    """Deep copy of the observable state (stock + orders) of a Bookstore."""
    return copy.deepcopy(store.stock), copy.deepcopy(store.orders)
