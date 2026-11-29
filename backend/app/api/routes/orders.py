from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session
from app.schemas.order import OrderCreate, OrderRead
from app.services.errors import InvalidOrderError, OrderNotFoundError
from app.services.orders import create_order, find_order

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order_endpoint(
    data: OrderCreate,
    session: AsyncSession = Depends(get_db_session),
) -> OrderRead:
    try:
        return await create_order(session, data)
    except InvalidOrderError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/{order_id}", response_model=OrderRead)
async def get_order_endpoint(
    order_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> OrderRead:
    try:
        return await find_order(session, order_id)
    except OrderNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
