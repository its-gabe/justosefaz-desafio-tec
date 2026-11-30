from decimal import Decimal
from uuid import uuid4

from pydantic import SecretStr

from app.core.config import Settings
from app.integrations.gateways import (
    GatewayCustomer,
    JuntosSeFazGateway,
    PaymentGatewayRequest,
    map_juntosefaz_status,
)


def test_juntosefaz_status_mapping() -> None:
    assert map_juntosefaz_status("pending") == "pending"
    assert map_juntosefaz_status("approved") == "approved"
    assert map_juntosefaz_status("declined") == "rejected"
    assert map_juntosefaz_status("failed") == "failed"


async def test_juntosefaz_create_payment_uses_bearer_token(monkeypatch) -> None:
    calls: dict[str, object] = {}

    class StubResponse:
        status_code = 201
        is_error = False

        def json(self) -> dict[str, object]:
            return {
                "id": "payments_test",
                "type": "payments",
                "status": "pending",
                "environment": "staging",
                "simulated": True,
                "pix_code": "SIMULATED_PIX_NOT_PAYABLE_payments_test",
            }

    class StubClient:
        def __init__(self, **kwargs) -> None:
            calls["timeout"] = kwargs["timeout"]

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args) -> None:
            return None

        async def request(self, method: str, url: str, **kwargs):
            calls["method"] = method
            calls["url"] = url
            calls["headers"] = kwargs["headers"]
            calls["payload"] = kwargs["json"]
            return StubResponse()

    monkeypatch.setattr("app.integrations.gateways.juntosefaz.httpx.AsyncClient", StubClient)
    gateway = JuntosSeFazGateway(
        Settings(
            juntosefaz_api_token=SecretStr("token-test"),
            juntosefaz_base_url="https://www.juntosefaz.com.br/gateway/api/v1",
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

    assert result.external_id == "payments_test"
    assert result.external_status == "pending"
    assert result.response["pix_code"].startswith("SIMULATED_PIX_NOT_PAYABLE_")
    assert calls["method"] == "POST"
    assert calls["url"] == "https://www.juntosefaz.com.br/gateway/api/v1/payments"
    assert calls["headers"] == {
        "Authorization": "Bearer token-test",
        "Content-Type": "application/json",
    }
    assert calls["payload"]["currency"] == "BRL"
    assert calls["payload"]["method"] == "pix"
    assert calls["payload"]["customer_id"] == "buyer-test"
    assert calls["payload"]["email"] == "cliente@example.com"


async def test_juntosefaz_query_by_reference_reads_data_list(monkeypatch) -> None:
    class StubResponse:
        status_code = 200
        is_error = False

        def json(self) -> dict[str, object]:
            return {
                "simulated": True,
                "data": [
                    {
                        "id": "payments_test",
                        "reference": "local-payment",
                        "status": "approved",
                    }
                ],
            }

    class StubClient:
        def __init__(self, **kwargs) -> None:
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args) -> None:
            return None

        async def request(self, method: str, url: str, **kwargs):
            assert method == "GET"
            assert url.endswith("/payments")
            assert kwargs["params"] == {"reference": "local-payment"}
            return StubResponse()

    monkeypatch.setattr("app.integrations.gateways.juntosefaz.httpx.AsyncClient", StubClient)
    gateway = JuntosSeFazGateway(
        Settings(juntosefaz_api_token=SecretStr("token-test"))
    )

    result = await gateway.query_payment(merchant_reference="local-payment")

    assert result.external_id == "payments_test"
    assert result.external_status == "approved"


async def test_juntosefaz_approve_uses_documented_action(monkeypatch) -> None:
    class StubResponse:
        status_code = 200
        is_error = False

        def json(self) -> dict[str, object]:
            return {
                "id": "payments_test",
                "type": "payments",
                "status": "approved",
                "environment": "staging",
                "simulated": True,
            }

    class StubClient:
        def __init__(self, **kwargs) -> None:
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args) -> None:
            return None

        async def request(self, method: str, url: str, **kwargs):
            assert method == "POST"
            assert url.endswith("/payments/payments_test/approve")
            assert kwargs["json"] == {"reason": "Aprovacao manual no workspace sandbox"}
            return StubResponse()

    monkeypatch.setattr("app.integrations.gateways.juntosefaz.httpx.AsyncClient", StubClient)
    gateway = JuntosSeFazGateway(Settings(juntosefaz_api_token=SecretStr("token-test")))

    result = await gateway.approve_payment("payments_test")

    assert result.external_id == "payments_test"
    assert result.external_status == "approved"
