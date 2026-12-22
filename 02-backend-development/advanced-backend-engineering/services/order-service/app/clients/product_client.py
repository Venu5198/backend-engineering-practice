"""Async HTTPX client for Product Service with explicit timeouts and error mapping."""

from __future__ import annotations

from typing import Any

import httpx

from shared.errors import ExternalServiceError, InsufficientStockError, NotFoundError


class ProductClient:
    def __init__(self, base_url: str, timeout_seconds: float = 5.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = httpx.Timeout(timeout_seconds)

    async def get_product(self, sku: str) -> dict[str, Any]:
        url = f"{self._base_url}/api/v1/products/{sku.upper()}"
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.get(url)
        except httpx.HTTPError as exc:
            raise ExternalServiceError(
                "Product Service is unreachable.",
                details={"sku": sku.upper(), "error": str(exc)},
            ) from exc

        if resp.status_code == 404:
            raise NotFoundError(f"Product '{sku.upper()}' not found.")
        if resp.status_code >= 400:
            raise ExternalServiceError(
                "Failed to fetch product details.",
                details={"sku": sku.upper(), "status_code": resp.status_code},
            )
        return resp.json()

    async def reserve_stock(self, sku: str, quantity: int, reference: str) -> dict[str, Any]:
        url = f"{self._base_url}/api/v1/products/{sku.upper()}/reserve"
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.post(url, json={"quantity": quantity, "reference": reference})
        except httpx.HTTPError as exc:
            raise ExternalServiceError(
                "Product Service failed during stock reservation.",
                details={"sku": sku.upper(), "error": str(exc)},
            ) from exc

        if resp.status_code == 404:
            raise NotFoundError(f"Product '{sku.upper()}' not found.")
        if resp.status_code == 409:
            body = resp.json().get("error", {})
            raise InsufficientStockError(
                body.get("message", f"Insufficient stock for SKU '{sku.upper()}'."),
                details=body.get("details", {}),
            )
        if resp.status_code >= 400:
            raise ExternalServiceError(
                "Stock reservation rejected by Product Service.",
                details={"sku": sku.upper(), "status_code": resp.status_code},
            )
        return resp.json()

    async def restore_stock(self, sku: str, quantity: int, reference: str) -> None:
        url = f"{self._base_url}/api/v1/products/{sku.upper()}/restore"
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.post(url, json={"quantity": quantity, "reference": reference})
                resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise ExternalServiceError(
                "Failed to restore stock during compensation.",
                details={"sku": sku.upper(), "quantity": quantity, "error": str(exc)},
            ) from exc
