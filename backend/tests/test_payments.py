from httpx import AsyncClient

from app.models import Product


async def create_order(client: AsyncClient, product: Product) -> str:
    response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": str(product.id), "quantity": 1}]},
    )
    assert response.status_code == 201
    return response.json()["id"]


async def test_payment_is_idempotent(
    client: AsyncClient,
    product: Product,
) -> None:
    order_id = await create_order(client, product)
    payload = {
        "order_id": order_id,
        "method": "PIX",
        "customer": {"name": "Cliente Teste", "email": "cliente@example.com"},
    }
    headers = {"Idempotency-Key": "payment-test-001"}

    first_response = await client.post("/api/v1/payments", json=payload, headers=headers)
    second_response = await client.post("/api/v1/payments", json=payload, headers=headers)

    assert first_response.status_code == 201
    assert second_response.status_code == 200
    assert first_response.json()["id"] == second_response.json()["id"]
    assert first_response.json()["status"] == "pending"
    assert first_response.json()["checkout_url"] == "https://checkout.example.test/payment"


async def test_payment_sync_updates_status(
    client: AsyncClient,
    product: Product,
) -> None:
    order_id = await create_order(client, product)
    response = await client.post(
        "/api/v1/payments",
        json={"order_id": order_id},
        headers={"Idempotency-Key": "payment-test-002"},
    )
    payment_id = response.json()["id"]

    sync_response = await client.post(f"/api/v1/payments/{payment_id}/sync")

    assert sync_response.status_code == 200
    assert sync_response.json()["status"] == "approved"


async def test_payment_approval_is_persisted_and_idempotent(
    client: AsyncClient,
    product: Product,
) -> None:
    order_id = await create_order(client, product)
    response = await client.post(
        "/api/v1/payments",
        json={"order_id": order_id},
        headers={"Idempotency-Key": "payment-test-approval"},
    )
    payment_id = response.json()["id"]

    approved_response = await client.post(f"/api/v1/payments/{payment_id}/approve")
    repeated_response = await client.post(f"/api/v1/payments/{payment_id}/approve")

    assert approved_response.status_code == 200
    assert approved_response.json()["status"] == "approved"
    assert repeated_response.status_code == 200
    assert repeated_response.json()["status"] == "approved"
