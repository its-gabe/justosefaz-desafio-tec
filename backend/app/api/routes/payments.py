from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session, get_payment_gateway
from app.integrations.gateways import PaymentGateway, PaymentGatewayError
from app.models import Payment
from app.schemas.payment import PaymentCreate, PaymentListItem, PaymentRead
from app.services.errors import (
    OrderNotFoundError,
    PaymentConflictError,
    PaymentNotFoundError,
)
from app.services.payments import approve_payment, create_payment, find_payment, sync_payment

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post(
    "",
    response_model=PaymentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Criar cobrança",
    description=(
        "Cria uma cobrança de teste para um pedido. "
        "Envie uma chave Idempotency-Key para evitar duplicidade."
    ),
)
async def create_payment_endpoint(
    data: PaymentCreate,
    response: Response,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=8, max_length=128)],
    session: AsyncSession = Depends(get_db_session),
    gateway: PaymentGateway = Depends(get_payment_gateway),
) -> PaymentRead:
    try:
        payment, created = await create_payment(session, gateway, data, idempotency_key)
    except OrderNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PaymentConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except PaymentGatewayError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    if not created:
        response.status_code = status.HTTP_200_OK
    return payment


@router.get(
    "",
    response_model=list[PaymentListItem],
    summary="Listar cobranças",
    description="Lista as últimas cobranças registradas.",
)
async def list_payments(
    session: AsyncSession = Depends(get_db_session),
) -> list[PaymentListItem]:
    result = await session.execute(select(Payment).order_by(Payment.created_at.desc()).limit(50))
    return [PaymentListItem.model_validate(payment) for payment in result.scalars().all()]


@router.get(
    "/{payment_id}",
    response_model=PaymentRead,
    summary="Consultar cobrança",
    description="Retorna os detalhes de uma cobrança registrada.",
)
async def get_payment_endpoint(
    payment_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> PaymentRead:
    try:
        return await find_payment(session, payment_id)
    except PaymentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/{payment_id}/sync",
    response_model=PaymentRead,
    summary="Atualizar situação",
    description="Consulta o serviço de testes e atualiza a situação registrada.",
)
async def sync_payment_endpoint(
    payment_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    gateway: PaymentGateway = Depends(get_payment_gateway),
) -> PaymentRead:
    try:
        return await sync_payment(session, gateway, payment_id)
    except PaymentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PaymentGatewayError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post(
    "/{payment_id}/approve",
    response_model=PaymentRead,
    summary="Confirmar cobrança",
    description=(
        "Confirma uma cobrança pendente no ambiente de testes e registra a "
        "mudança para aparecer nos indicadores."
    ),
)
async def approve_payment_endpoint(
    payment_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    gateway: PaymentGateway = Depends(get_payment_gateway),
) -> PaymentRead:
    try:
        return await approve_payment(session, gateway, payment_id)
    except PaymentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PaymentConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except PaymentGatewayError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
