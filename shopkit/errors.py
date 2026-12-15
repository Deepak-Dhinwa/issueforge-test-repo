"""Errors raised by shopkit."""


class ShopError(Exception):
    """Base class for shopkit errors."""


class UnknownProduct(ShopError):
    pass


class OutOfStock(ShopError):
    pass


class InvalidTransition(ShopError):
    pass


class EmptyCart(ShopError):
    pass
