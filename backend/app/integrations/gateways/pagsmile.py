from __future__ import annotations

import hashlib
import hmac
import json
import time
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import httpx

from app.core.config import Settings, settings
from app.integrations.gateways.base import (
    GatewayPaymentResult,
    PaymentGatewayError,
    PaymentGatewayRequest,
)

PAGSMILE_SUCCESS_CODE = "10000"
PAGSMILE_STATUS_MAP = {
    "INITIAL": "pending",
    "PROCESSING": "pending",
    "SUCCESS": "approved",
    "REFUSED": "rejected",
    "REFUSE_FAILED": "rejected",
    "CANCEL": "cancelled",
    "EXPIRED": "expired",
}


class InvalidPagsmileSignature(ValueError):
    pass


def map_pagsmile_status(external_status: str | None) -> str:
    if external_status is None:
        return "pending"
    try:
        return PAGSMILE_STATUS_MAP[external_status.upper()]
    except KeyError as exc:
        raise PaymentGatewayError(
            f"Status Pagsmile não mapeado: {external_status}",
            retryable=False,
        ) from exc


def verify_pagsmile_signature(
    raw_body: bytes,
    signature_header: str | None,
    secret: str,
    *,
    now: int | None = None,
    tolerance_seconds: int = 300,
) -> None:
    if not secret:
        raise InvalidPagsmileSignature("Segredo de webhook não configurado.")
    if not signature_header:
        raise InvalidPagsmileSignature("Assinatura ausente.")

    parts: dict[str, str] = {}
    for item in signature_header.split(","):
        key, separator, value = item.strip().partition("=")
        if separator and key and value:
            parts[key] = value

    timestamp = parts.get("t")
    received_signature = parts.get("v2")
    if not timestamp or not received_signature:
        raise InvalidPagsmileSignature("Formato de assinatura inválido.")

    try:
        timestamp_value = int(timestamp)
    except ValueError as exc:
        raise InvalidPagsmileSignature("Timestamp de assinatura inválido.") from exc

    current_time = int(time.time()) if now is None else now
    if tolerance_seconds > 0 and abs(current_time - timestamp_value) > tolerance_seconds:
        raise InvalidPagsmileSignature("Assinatura expirada.")

    expected_signature = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_signature, received_signature):
        raise InvalidPagsmileSignature("Assinatura inválida.")


class PagsmileGateway:
    """Adapter for Pagsmile's checkout-page payin flow."""

    def __init__(self, gateway_settings: Settings = settings) -> None:
        self.settings = gateway_settings

    @property
    def is_configured(self) -> bool:
        return bool(
            self.settings.pagsmile_app_id
            and self.settings.pagsmile_security_key.get_secret_value()
        )

    async def create_checkout(self, request: PaymentGatewayRequest) -> GatewayPaymentResult:
        self._ensure_configured()
        payload: dict[str, Any] = {
            "app_id": self.settings.pagsmile_app_id,
            "out_trade_no": str(request.payment_id),
            "notify_url": self._notify_url(),
            "timestamp": self._timestamp(),
            "subject": f"Pedido PayFlow {request.order_id}",
            "order_amount": self._format_amount(request.amount),
            "order_currency": "BRL",
            "content": f"Pagamento do pedido {request.order_id}",
            "buyer_id": request.buyer_id,
            "trade_type": "WEB",
            "return_url": self.settings.frontend_url.rstrip("/"),
        }
        if request.method:
            payload["method"] = request.method
        self._add_customer(payload, request)

        data = await self._post("/trade/create", payload)
        result = self._parse_success(data, fallback_external_id=None)
        return result

    async def query_payment(
        self,
        *,
        external_id: str | None = None,
        merchant_reference: str | None = None,
    ) -> GatewayPaymentResult:
        self._ensure_configured()
        if not external_id and not merchant_reference:
            raise PaymentGatewayError("É necessário informar o identificador do pagamento.")

        payload: dict[str, Any] = {
            "app_id": self.settings.pagsmile_app_id,
            "timestamp": self._timestamp(),
        }
        if external_id:
            payload["trade_no"] = external_id
        else:
            payload["out_trade_no"] = merchant_reference

        data = await self._post("/trade/query", payload)
        return self._parse_success(data, fallback_external_id=external_id or merchant_reference)

    async def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.settings.pagsmile_base_url.rstrip('/')}{path}"
        auth = (
            self.settings.pagsmile_app_id,
            self.settings.pagsmile_security_key.get_secret_value(),
        )
        try:
            async with httpx.AsyncClient(timeout=self.settings.pagsmile_timeout_seconds) as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers={"Content-Type": "application/json; charset=UTF-8"},
                    auth=auth,
                )
        except httpx.TimeoutException as exc:
            raise PaymentGatewayError(
                "O gateway excedeu o tempo limite.",
                retryable=True,
            ) from exc
        except httpx.HTTPError as exc:
            raise PaymentGatewayError(
                "Não foi possível conectar ao gateway.",
                retryable=True,
            ) from exc

        try:
            data = response.json()
        except (ValueError, json.JSONDecodeError) as exc:
            raise PaymentGatewayError("O gateway retornou uma resposta inválida.") from exc

        if response.is_error:
            raise PaymentGatewayError(
                f"Gateway indisponível (HTTP {response.status_code}).",
                retryable=response.status_code >= 500,
            )
        if not isinstance(data, dict):
            raise PaymentGatewayError("O gateway retornou um formato inválido.")
        return data

    def _parse_success(
        self,
        data: dict[str, Any],
        *,
        fallback_external_id: str | None,
    ) -> GatewayPaymentResult:
        if str(data.get("code", "")) != PAGSMILE_SUCCESS_CODE:
            error_code = data.get("sub_code") or data.get("code") or "unknown"
            raise PaymentGatewayError(f"Pagamento rejeitado pelo gateway ({error_code}).")

        external_id = data.get("trade_no") or fallback_external_id
        if not external_id:
            raise PaymentGatewayError("Resposta do gateway sem identificador de transação.")

        response = {
            key: data[key]
            for key in ("code", "msg", "trade_no", "out_trade_no", "trade_status")
            if key in data
        }
        checkout_url = data.get("web_url") or data.get("pay_url") or data.get("check_url")
        return GatewayPaymentResult(
            external_id=str(external_id),
            external_status=self._optional_string(data.get("trade_status")),
            checkout_url=self._optional_string(checkout_url),
            response=response,
        )

    def _ensure_configured(self) -> None:
        if not self.is_configured:
            raise PaymentGatewayError(
                "Credenciais de sandbox Pagsmile não configuradas.",
                retryable=False,
            )

    def _notify_url(self) -> str:
        return f"{self.settings.public_api_url.rstrip('/')}/api/v1/webhooks/pagsmile"

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def _format_amount(amount: Decimal) -> str:
        return f"{amount.quantize(Decimal('0.01')):.2f}"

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
        if customer:
            payload["customer"] = customer
