from uuid import uuid4

import pytest
from httpx import AsyncClient

from app.models import Product


@pytest.mark.asyncio
async def test_create_order_calculates_total_from_persisted_prices(
    client: AsyncClient,
    product: Product,
) -> None:
    response = await client.post(
        "/api/v1/orders",
        json={
            "items": [
                {
                    "product_id": str(product.id),
                    "quantity": 2,
                }
            ]
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["total_amount"] == "59.80"
    assert body["items"][0]["unit_price"] == "29.90"
    assert body["items"][0]["subtotal"] == "59.80"


@pytest.mark.asyncio
async def test_create_order_rejects_unknown_product(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": str(uuid4()), "quantity": 1}]},
    )

    assert response.status_code == 422
    assert "não foram encontrados" in response.json()["detail"]
