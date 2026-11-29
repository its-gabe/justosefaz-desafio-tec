from app.core.database import get_db_session
from app.integrations.gateways import PagsmileGateway, PaymentGateway

__all__ = ["get_db_session", "get_payment_gateway"]


def get_payment_gateway() -> PaymentGateway:
    return PagsmileGateway()
