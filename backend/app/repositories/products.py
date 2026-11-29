from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Product


async def list_active_products(session: AsyncSession) -> list[Product]:
    result = await session.execute(
        select(Product).where(Product.active.is_(True)).order_by(Product.created_at, Product.name)
    )
    return list(result.scalars().all())


async def get_products_by_ids(session: AsyncSession, product_ids: list[UUID]) -> list[Product]:
    result = await session.execute(select(Product).where(Product.id.in_(product_ids)))
    return list(result.scalars().all())
