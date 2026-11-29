import json

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db_session
from app.integrations.gateways import (
    InvalidPagsmileSignature,
    PaymentGatewayError,
    verify_pagsmile_signature,
)
from app.services.errors import PaymentNotFoundError
from app.services.webhooks import process_pagsmile_webhook

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/pagsmile", status_code=status.HTTP_200_OK)
async def pagsmile_webhook(
    request: Request,
    pagsmile_signature: str | None = Header(default=None, alias="Pagsmile-Signature"),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    raw_body = await request.body()
    secret = (
        settings.pagsmile_webhook_secret.get_secret_value()
        or settings.pagsmile_security_key.get_secret_value()
    )
    try:
        verify_pagsmile_signature(
            raw_body,
            pagsmile_signature,
            secret,
            tolerance_seconds=settings.pagsmile_signature_tolerance_seconds,
        )
    except InvalidPagsmileSignature as exc:
        raise HTTPException(status_code=401, detail="Assinatura de webhook inválida.") from exc

    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="Payload de webhook inválido.") from exc
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Payload de webhook inválido.")

    try:
        _, duplicate = await process_pagsmile_webhook(
            session,
            raw_body=raw_body,
            payload=payload,
        )
    except PaymentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PaymentGatewayError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"result": "success", "duplicate": duplicate}
