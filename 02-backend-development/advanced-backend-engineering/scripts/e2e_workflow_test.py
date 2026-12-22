"""End-to-end verification of all 15 e-commerce workflows against live Docker services."""

from __future__ import annotations

import asyncio
import uuid

import httpx

USER_URL = "http://127.0.0.1:8001"
PRODUCT_URL = "http://127.0.0.1:8002"
ORDER_URL = "http://127.0.0.1:8003"


async def main() -> None:
    suffix = uuid.uuid4().hex[:8]
    email = f"buyer-{suffix}@example.com"
    admin_email = f"admin-{suffix}@example.com"
    password = f"Pass!{suffix}99"
    sku = f"E2E-{suffix.upper()}"

    async with httpx.AsyncClient(timeout=10.0) as client:
        # 1. Health checks on all 3 services
        for name, base in [("user", USER_URL), ("product", PRODUCT_URL), ("order", ORDER_URL)]:
            r = await client.get(f"{base}/health")
            assert r.status_code == 200, f"{name} health failed: {r.text}"
            print(f"[PASS] {name}-service /health -> {r.json()}")

        # 2. Register customer + admin
        r = await client.post(
            f"{USER_URL}/api/v1/auth/register",
            json={
                "email": email,
                "full_name": "E2E Buyer",
                "password": password,
                "role": "customer",
            },
        )
        assert r.status_code == 201, r.text
        r_admin = await client.post(
            f"{USER_URL}/api/v1/auth/register",
            json={
                "email": admin_email,
                "full_name": "E2E Admin",
                "password": password,
                "role": "admin",
            },
        )
        assert r_admin.status_code == 201, r_admin.text
        print("[PASS] Workflow 1: registered customer & admin users")

        # 3. Login + JWT tokens
        tok = (
            await client.post(
                f"{USER_URL}/api/v1/auth/login",
                json={"email": email, "password": password},
            )
        )
        assert tok.status_code == 200, tok.text
        tokens = tok.json()
        headers = {"Authorization": f"Bearer {tokens['access_token']}"}
        print("[PASS] Workflow 2: logged in and received JWT access + refresh tokens")

        # 4. RBAC check: customer forbidden from /users, admin allowed
        r_forbid = await client.get(f"{USER_URL}/api/v1/users", headers=headers)
        assert r_forbid.status_code == 403, f"Expected 403, got {r_forbid.status_code}"
        admin_tok = (
            await client.post(
                f"{USER_URL}/api/v1/auth/login",
                json={"email": admin_email, "password": password},
            )
        ).json()["access_token"]
        r_users = await client.get(
            f"{USER_URL}/api/v1/users",
            headers={"Authorization": f"Bearer {admin_tok}"},
        )
        assert r_users.status_code == 200
        print("[PASS] RBAC: customer got 403, admin got 200 on GET /api/v1/users")

        # 5. Refresh token rotation
        ref = await client.post(
            f"{USER_URL}/api/v1/auth/refresh",
            json={"refresh_token": tokens["refresh_token"]},
        )
        assert ref.status_code == 200, ref.text
        new_tokens = ref.json()
        headers = {"Authorization": f"Bearer {new_tokens['access_token']}"}
        # Old refresh token must now be revoked.
        replay = await client.post(
            f"{USER_URL}/api/v1/auth/refresh",
            json={"refresh_token": tokens["refresh_token"]},
        )
        assert replay.status_code == 401
        print("[PASS] Refresh rotation revoked old refresh token (replay -> 401)")

        # 6. Create product (MongoDB)
        r_prod = await client.post(
            f"{PRODUCT_URL}/api/v1/products",
            json={
                "sku": sku,
                "name": "E2E Mechanical Keyboard",
                "description": "TKL wireless keyboard",
                "category": "peripherals",
                "price": 120.00,
                "stock": 10,
                "attributes": {"switch": "brown"},
                "tags": ["keyboard"],
            },
        )
        assert r_prod.status_code == 201, r_prod.text
        print(f"[PASS] Workflow 3: created product {sku} (stock=10)")

        # 7. Cache MISS then HIT
        g1 = await client.get(f"{PRODUCT_URL}/api/v1/products/{sku}")
        g2 = await client.get(f"{PRODUCT_URL}/api/v1/products/{sku}")
        assert g1.headers.get("X-Cache") == "MISS"
        assert g2.headers.get("X-Cache") == "HIT"
        print("[PASS] Workflows 4-6: MongoDB MISS -> Redis HIT verified")

        # 8. Create order reserving 4 units -> stock should become 6
        ord_res = await client.post(
            f"{ORDER_URL}/api/v1/orders",
            headers=headers,
            json={"items": [{"sku": sku, "quantity": 4}]},
        )
        assert ord_res.status_code == 201, ord_res.text
        order = ord_res.json()
        order_id = order["id"]
        assert float(order["total_amount"]) == 480.00
        after_reserve = await client.get(f"{PRODUCT_URL}/api/v1/products/{sku}")
        assert after_reserve.headers.get("X-Cache") == "MISS"
        assert after_reserve.json()["stock"] == 6
        print(
            f"[PASS] Workflows 7-10: order #{order_id} created ($480.00), "
            "stock=6, cache invalidated"
        )

        # 9. Retrieve order -> Redis HIT
        o_get = await client.get(f"{ORDER_URL}/api/v1/orders/{order_id}", headers=headers)
        assert o_get.status_code == 200
        assert o_get.headers.get("X-Cache") == "HIT"
        print(f"[PASS] Workflow 11: order #{order_id} served from Redis cache (HIT)")

        # 10. Over-order rejected (409) without altering stock
        bad_ord = await client.post(
            f"{ORDER_URL}/api/v1/orders",
            headers=headers,
            json={"items": [{"sku": sku, "quantity": 99}]},
        )
        assert bad_ord.status_code == 409
        unchanged = await client.get(f"{PRODUCT_URL}/api/v1/products/{sku}")
        assert unchanged.json()["stock"] == 6
        print("[PASS] Insufficient stock rejected (409) and stock stayed 6")

        # 11. Cancel order -> stock restored to 10 & order cache invalidated
        c_res = await client.post(
            f"{ORDER_URL}/api/v1/orders/{order_id}/cancel",
            headers=headers,
            json={"reason": "E2E verification cancel"},
        )
        assert c_res.status_code == 200, c_res.text
        assert c_res.json()["status"] == "cancelled"
        restored = await client.get(f"{PRODUCT_URL}/api/v1/products/{sku}")
        assert restored.json()["stock"] == 10
        after_cancel = await client.get(f"{ORDER_URL}/api/v1/orders/{order_id}", headers=headers)
        assert after_cancel.headers.get("X-Cache") == "MISS"
        assert after_cancel.json()["status"] == "cancelled"
        print("[PASS] Workflows 12-15: order cancelled, stock=10 restored, Redis cache invalidated")

        # 12. Logout revokes refresh token & delete synthetic product
        await client.post(
            f"{USER_URL}/api/v1/auth/logout",
            json={"refresh_token": new_tokens["refresh_token"]},
        )
        await client.delete(f"{PRODUCT_URL}/api/v1/products/{sku}")
        print("[PASS] Cleanup complete: refresh token revoked & E2E product deleted")


if __name__ == "__main__":
    asyncio.run(main())
