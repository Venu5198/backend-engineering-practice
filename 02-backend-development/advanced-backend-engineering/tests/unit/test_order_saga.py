"""Unit tests for Order Service Saga compensation on partial failure and DB errors."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from shared.errors import InsufficientStockError

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ORDER_ROOT = PROJECT_ROOT / "services" / "order-service"


def _load_order_modules():
    """Load Order Service modules cleanly without colliding with other services' `app` package."""
    # Remove any cached `app.*` modules from another service test run.
    for name in [k for k in list(sys.modules) if k == "app" or k.startswith("app.")]:
        del sys.modules[name]
    sys.path.insert(0, str(ORDER_ROOT))
    try:
        config_mod = importlib.import_module("app.config")
        schema_mod = importlib.import_module("app.schemas.order")
        service_mod = importlib.import_module("app.services.order_service")
        return config_mod, schema_mod, service_mod
    finally:
        sys.path.remove(str(ORDER_ROOT))


class FakeProductClient:
    def __init__(self, fail_reserve_sku: str | None = None) -> None:
        self.fail_reserve_sku = fail_reserve_sku
        self.reserved: list[tuple[str, int]] = []
        self.restored: list[tuple[str, int]] = []

    async def get_product(self, sku: str) -> dict:
        return {"sku": sku, "name": f"Product {sku}", "price": 25.00}

    async def reserve_stock(self, sku: str, quantity: int, reference: str) -> dict:
        if sku == self.fail_reserve_sku:
            raise InsufficientStockError(f"Insufficient stock for {sku}")
        self.reserved.append((sku, quantity))
        return {"sku": sku, "stock": 10 - quantity}

    async def restore_stock(self, sku: str, quantity: int, reference: str) -> None:
        self.restored.append((sku, quantity))


async def test_saga_compensates_first_item_when_second_item_fails() -> None:
    config_mod, schema_mod, service_mod = _load_order_modules()
    session = SimpleNamespace(commit=AsyncMock(), rollback=AsyncMock())
    client = FakeProductClient(fail_reserve_sku="SKU-2")
    svc = service_mod.OrderService(
        session=session,
        redis=None,
        product_client=client,
        settings=config_mod.Settings(),
    )

    items = [
        schema_mod.OrderItemCreate(sku="SKU-1", quantity=2),
        schema_mod.OrderItemCreate(sku="SKU-2", quantity=5),
    ]
    with pytest.raises(InsufficientStockError):
        await svc.create_order(user_id=1, items=items)

    assert client.reserved == [("SKU-1", 2)]
    assert client.restored == [("SKU-1", 2)]
    session.commit.assert_not_awaited()


async def test_saga_compensates_all_items_when_postgres_commit_fails() -> None:
    config_mod, schema_mod, service_mod = _load_order_modules()
    session = SimpleNamespace(
        commit=AsyncMock(side_effect=RuntimeError("db connection lost")),
        rollback=AsyncMock(),
    )
    client = FakeProductClient()
    svc = service_mod.OrderService(
        session=session,
        redis=None,
        product_client=client,
        settings=config_mod.Settings(),
    )
    svc._repo.create_order = AsyncMock(return_value=SimpleNamespace(id=99))

    items = [
        schema_mod.OrderItemCreate(sku="SKU-A", quantity=1),
        schema_mod.OrderItemCreate(sku="SKU-B", quantity=3),
    ]
    with pytest.raises(RuntimeError, match="db connection lost"):
        await svc.create_order(user_id=7, items=items)

    session.rollback.assert_awaited_once()
    assert sorted(client.restored) == [("SKU-A", 1), ("SKU-B", 3)]
