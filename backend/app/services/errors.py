class DomainError(Exception):
    """Base exception for errors that can be presented as an API response."""


class OrderNotFoundError(DomainError):
    pass


class PaymentNotFoundError(DomainError):
    pass


class InvalidOrderError(DomainError):
    pass


class PaymentConflictError(DomainError):
    pass
