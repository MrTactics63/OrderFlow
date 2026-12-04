from copy import deepcopy
from datetime import datetime, timedelta
import pytest
from orders import cancel_order


TEST_NOW = datetime(2026, 5, 2, 12, 0, 0)

def make_order(status, age=timedelta()):
    return {
        "id": "ORD-TEST",
        "status": status,
        "created_at": (TEST_NOW - age).isoformat(),
        "customer_id": "CUS-001",
        "payment_method": "CARD",
        "delivery_method": "COURIER",
        "items": [{"product_id": "P-001", "quantity": 2, "unit_price": 50}],
    }

@pytest.mark.parametrize(
    "status,age",
    [
        ("NEW", timedelta(days=100)),
        ("PAID", timedelta(minutes=29)),
        ("PAID", timedelta(minutes=30)),
        ("PROCESSING", timedelta(minutes=14)),
        ("PROCESSING", timedelta(minutes=15)),
    ],
)
def test_successful_cancellation(status, age):
    order = make_order(status, age)
    original = deepcopy(order)
    cancel_order(order, now=TEST_NOW)
    assert order["status"] == "CANCELLED"
    original["status"] = "CANCELLED"
    assert order == original


@pytest.mark.parametrize(
    "status,age",
    [
        ("PAID", timedelta(minutes=30, seconds=1)),
        ("PROCESSING", timedelta(minutes=15, seconds=1)),
    ],
)
def test_cancellation_after_time_limit(status, age):
    order = make_order(status, age)
    original = deepcopy(order)
    with pytest.raises(ValueError):
        cancel_order(order, now=TEST_NOW)
    assert order == original

@pytest.mark.parametrize(
    "status",
    ["SHIPPED", "DELIVERED", "CANCELLED"],
)
def test_cancellation_forbidden_status(status):
    order = make_order(status)
    original = deepcopy(order)
    with pytest.raises(ValueError):
        cancel_order(order, now=TEST_NOW)
    assert order == original

def test_cancellation_with_invalid_created_at():
    order = make_order("PAID")
    order["created_at"] = "niepoprawna-data"
    original = deepcopy(order)
    with pytest.raises(ValueError):
        cancel_order(order, now=TEST_NOW)
    assert order == original
