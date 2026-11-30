from __future__ import annotations

import json
from typing import Any
from urllib.parse import quote

import httpx

from app.core.config import Settings, settings
from app.integrations.gateways.base import (
    GatewayPaymentResult,
    PaymentGatewayError,
    PaymentGatewayRequest,
)

JUNTOSEFAZ_STATUS_MAP = {
    "PENDING": "pending",
    "APPROVED": "approved",
    "DECLINED": "rejected",
    "REJECTED": "rejected",
    "FAILED": "failed",
    "CANCELLED": "cancelled",
    "CANCELED": "cancelled",
    "EXPIRED": "expired",
}


def map_juntosefaz_status(external_status: str | None) -> str:
    if external_status is None:
        return "pending"
    try:
        return JUNTOSEFAZ_STATUS_MAP[external_status.upper()]
    except KeyError as exc:
        raise PaymentGatewayError(
            f"Status Juntos Se Faz não mapeado: {external_status}",
            retryable=False,
        ) from exc


class JuntosSeFazGateway:
    """Adapter for the Juntos Se Faz staging REST API."""

    def __init__(self, gateway_settings: Settings = settings) -> None:
        self.settings = gateway_settings

    @property
    def is_configured(self) -> bool:
        return bool(self.settings.juntosefaz_api_token.get_secret_value())

    async def create_checkout(self, request: PaymentGatewayRequest) -> GatewayPaymentResult:
        self._ensure_configured()
        payload: dict[str, Any] = {
            "amount": float(request.amount),
            "currency": "BRL",
            "description": f"Pedido PayFlow {request.order_id}",
            "reference": str(request.payment_id),
            "customer_id": request.buyer_id,
            "method": self._normalize_method(request.method),
        }
        self._add_customer(payload, request)

        data = await self._request("POST", "/payments", json_payload=payload)
        return self._parse_result(data, fallback_external_id=None)

    async def query_payment(
        self,
        *,
        external_id: str | None = None,
        merchant_reference: str | None = None,
    ) -> GatewayPaymentResult:
        self._ensure_configured()
        if not external_id and not merchant_reference:
            raise PaymentGatewayError("É necessário informar o identificador do pagamento.")

        if external_id:
            data = await self._request(
                "GET",
                f"/payments/{quote(external_id, safe='')}",
                params={"reference": merchant_reference} if merchant_reference else None,
            )
        else:
            data = await self._request(
                "GET",
                "/payments",
                params={"reference": merchant_reference},
            )

        return self._parse_result(
            data,
            fallback_external_id=external_id or merchant_reference,
        )

    async def approve_payment(self, external_id: str) -> GatewayPaymentResult:
        self._ensure_configured()
        data = await self._request(
            "POST",
            f"/payments/{quote(external_id, safe='')}/approve",
            json_payload={"reason": "Aprovacao manual no workspace sandbox"},
        )
        return self._parse_result(data, fallback_external_id=external_id)

    async def _request(
        self,
        method: str,
        path: str,
        *,
        json_payload: dict[str, Any] | None = None,
        params: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        url = f"{self.settings.juntosefaz_base_url.rstrip('/')}{path}"
        headers = {
            "Authorization": f"Bearer {self.settings.juntosefaz_api_token.get_secret_value()}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(
                timeout=self.settings.juntosefaz_timeout_seconds
            ) as client:
                response = await client.request(
                    method,
                    url,
                    headers=headers,
                    json=json_payload,
                    params=params,
                )
        except httpx.TimeoutException as exc:
            raise PaymentGatewayError(
                "O gateway Juntos Se Faz excedeu o tempo limite.",
                retryable=True,
            ) from exc
        except httpx.HTTPError as exc:
            raise PaymentGatewayError(
                "Não foi possível conectar ao gateway Juntos Se Faz.",
                retryable=True,
            ) from exc

        try:
            data = response.json()
        except (ValueError, json.JSONDecodeError) as exc:
            raise PaymentGatewayError("O gateway retornou uma resposta inválida.") from exc

        if response.is_error:
            error = data.get("error") if isinstance(data, dict) else None
            suffix = f": {error}" if error else ""
            raise PaymentGatewayError(
                f"Gateway Juntos Se Faz indisponível (HTTP {response.status_code}){suffix}.",
                retryable=response.status_code >= 500,
            )
        if not isinstance(data, dict):
            raise PaymentGatewayError("O gateway retornou um formato inválido.")
        return data

    def _parse_result(
        self,
        data: dict[str, Any],
        *,
        fallback_external_id: str | None,
    ) -> GatewayPaymentResult:
        resource = self._resource_from_response(data)
        external_id = (
            resource.get("id")
            or resource.get("payment_id")
            or resource.get("transaction_id")
            or fallback_external_id
        )
        if not external_id:
            raise PaymentGatewayError("Resposta do gateway sem identificador de transação.")

        response = {
            key: resource[key]
            for key in (
                "amount",
                "currency",
                "reference",
                "method",
                "id",
                "type",
                "status",
                "environment",
                "simulated",
                "created_at",
                "pix_code",
            )
            if key in resource
        }
        checkout_url = resource.get("checkout_url") or resource.get("payment_url") or resource.get(
            "url"
        )
        return GatewayPaymentResult(
            external_id=str(external_id),
            external_status=self._optional_string(resource.get("status")),
            checkout_url=self._optional_string(checkout_url),
            response=response,
        )

    @staticmethod
    def _resource_from_response(data: dict[str, Any]) -> dict[str, Any]:
        resources = data.get("data")
        if isinstance(resources, list):
            if not resources or not isinstance(resources[0], dict):
                raise PaymentGatewayError("Pagamento não encontrado no gateway.")
            return resources[0]
        return data

    def _ensure_configured(self) -> None:
        if not self.is_configured:
            raise PaymentGatewayError(
                "Token de staging Juntos Se Faz não configurado.",
                retryable=False,
            )

    @staticmethod
    def _normalize_method(method: str | None) -> str:
        return (method or "pix").strip().lower()

    @staticmethod
    def _optional_string(value: Any) -> str | None:
        return str(value) if value is not None and str(value) else None

    @staticmethod
    def _add_customer(payload: dict[str, Any], request: PaymentGatewayRequest) -> None:
        customer = {
            key: value
            for key, value in {
                "name": request.customer.name,
                "email": request.customer.email,
                "phone": request.customer.phone,
            }.items()
            if value
        }
        payload.update(customer)
