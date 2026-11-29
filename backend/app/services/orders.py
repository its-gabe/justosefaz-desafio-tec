from decimal import Decimal
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Order, OrderItem
from app.repositories import get_order, get_products_by_ids
from app.schemas.order import OrderCreate, OrderItemRead, OrderRead
from app.services.errors import InvalidOrderError, OrderNotFoundError


def serialize_order(order: Order) -> OrderRead:
    return OrderRead(
        id=order.id,
        status=order.status,
        total_amount=order.total_amount,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[
            OrderItemRead(
                id=item.id,
                product_id=item.product_id,
                product_name=item.product.name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.subtotal,
            )
            for item in order.items
        ],
    )


async def create_order(session: AsyncSession, data: OrderCreate) -> OrderRead:
    product_ids = [item.product_id for item in data.items]
    products = await get_products_by_ids(session, product_ids)
    products_by_id = {product.id: product for product in products}

    missing_ids = [product_id for product_id in product_ids if product_id not in products_by_id]
    if missing_ids:
        raise InvalidOrderError("Um ou mais produtos não foram encontrados.")

    inactive_products = [
        product.name for product in products if not product.active and product.id in product_ids
    ]
    if inactive_products:
        raise InvalidOrderError("Produtos inativos não podem ser adicionados ao pedido.")

    order = Order(total_amount=Decimal("0.00"))
    for requested_item in data.items:
        product = products_by_id[requested_item.product_id]
        subtotal = (product.price * requested_item.quantity).quantize(Decimal("0.01"))
        order.items.append(
            OrderItem(
                product=product,
                quantity=requested_item.quantity,
                unit_price=product.price,
                subtotal=subtotal,
            )
        )
        order.total_amount += subtotal

    session.add(order)
    await session.commit()

    persisted_order = await get_order(session, order.id)
    if persisted_order is None:
        raise OrderNotFoundError("Não foi possível recuperar o pedido criado.")
    return serialize_order(persisted_order)


async def find_order(session: AsyncSession, order_id: UUID) -> OrderRead:
    order = await get_order(session, order_id)
    if order is None:
        raise OrderNotFoundError("Pedido não encontrado.")
    return serialize_order(order)
