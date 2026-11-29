import hashlib
import hmac
import json
import time
from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import SecretStr

from app.core.config import Settings
from app.integrations.gateways import (
    GatewayCustomer,
    InvalidPagsmileSignature,
    PagsmileGateway,
    PaymentGatewayRequest,
    verify_pagsmile_signature,
)


def test_pagsmile_signature_uses_raw_body() -> None:
    body = b'{"trade_no":"trade-1","trade_status":"SUCCESS"}'
    secret = "webhook-secret"
    signature = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    header = f"t={int(time.time())},v2={signature}"

    verify_pagsmile_signature(body, header, secret)


def test_pagsmile_signature_rejects_modified_body() -> None:
    body = json.dumps({"trade_no": "trade-1"}).encode()
    secret = "webhook-secret"
    signature = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()

    with pytest.raises(InvalidPagsmileSignature):
        verify_pagsmile_signature(
            b'{"trade_no":"trade-2"}',
            f"t={int(time.time())},v2={signature}",
            secret,
        )


async def test_pagsmile_checkout_uses_documented_payload(monkeypatch) -> None:
    calls: dict[str, object] = {}

    class StubResponse:
        status_code = 200
        is_error = False

        def json(self) -> dict[str, str]:
            return {
                "code": "10000",
                "msg": "Success",
                "trade_no": "trade-123",
                "trade_status": "INITIAL",
                "web_url": "https://checkout.example.test/prepay",
            }

    class StubClient:
        def __init__(self, **kwargs) -> None:
            calls["timeout"] = kwargs["timeout"]

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args) -> None:
            return None

        async def post(self, url: str, **kwargs):
            calls["url"] = url
            calls["auth"] = kwargs["auth"]
            calls["payload"] = kwargs["json"]
            return StubResponse()

    monkeypatch.setattr("app.integrations.gateways.pagsmile.httpx.AsyncClient", StubClient)
    gateway = PagsmileGateway(
        Settings(
            pagsmile_app_id="app-test",
            pagsmile_security_key=SecretStr("key-test"),
            public_api_url="https://api.example.test",
            frontend_url="https://payflow.example.test",
        )
    )
    request = PaymentGatewayRequest(
        payment_id=uuid4(),
        order_id=uuid4(),
        amount=Decimal("49.90"),
        method="PIX",
        buyer_id="buyer-test",
        customer=GatewayCustomer(name="Cliente", email="cliente@example.com"),
    )

    result = await gateway.create_checkout(request)
    payload = calls["payload"]

    assert result.external_id == "trade-123"
    assert result.external_status == "INITIAL"
    assert result.checkout_url == "https://checkout.example.test/prepay"
    assert calls["url"] == "https://gateway-test.pagsmile.com/trade/create"
    assert calls["auth"] == ("app-test", "key-test")
    assert payload["app_id"] == "app-test"
    assert payload["order_amount"] == "49.90"
    assert payload["order_currency"] == "BRL"
    assert payload["method"] == "PIX"
    assert payload["customer"]["email"] == "cliente@example.com"
