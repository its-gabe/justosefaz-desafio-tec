from collections.abc import AsyncGenerator
from decimal import Decimal
from uuid import uuid4

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api.dependencies import get_db_session, get_payment_gateway
from app.integrations.gateways import GatewayPaymentResult
from app.main import app
from app.models import Base, Product


class FakeGateway:
    async def create_checkout(self, request):
        return GatewayPaymentResult(
            external_id=f"trade-{request.payment_id}",
            external_status="INITIAL",
            checkout_url="https://checkout.example.test/payment",
            response={
                "code": "10000",
                "trade_no": f"trade-{request.payment_id}",
                "trade_status": "INITIAL",
            },
        )

    async def query_payment(self, *, external_id=None, merchant_reference=None):
        return GatewayPaymentResult(
            external_id=external_id or merchant_reference or "trade-test",
            external_status="SUCCESS",
            response={
                "code": "10000",
                "trade_no": external_id,
                "trade_status": "SUCCESS",
            },
        )

    async def approve_payment(self, external_id):
        return GatewayPaymentResult(
            external_id=external_id,
            external_status="SUCCESS",
            response={
                "trade_no": external_id,
                "trade_status": "SUCCESS",
            },
        )


@pytest_asyncio.fixture
async def session_factory() -> AsyncGenerator[async_sessionmaker[AsyncSession], None]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
    try:
        yield factory
    finally:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()


@pytest_asyncio.fixture
async def client(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncClient, None]:
    async def override_db() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_db
    app.dependency_overrides[get_payment_gateway] = FakeGateway
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as async_client:
        yield async_client
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def product(session_factory: async_sessionmaker[AsyncSession]) -> Product:
    async with session_factory() as session:
        product = Product(
            id=uuid4(),
            name="Produto de teste",
            description="Produto usado nos testes.",
            price=Decimal("29.90"),
            active=True,
        )
        session.add(product)
        await session.commit()
        return product
