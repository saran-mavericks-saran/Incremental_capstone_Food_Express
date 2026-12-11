class FoodExpressError(Exception):
    """Base exception for FoodExpress."""


class EmptyOrderError(FoodExpressError):
    """Raised when an order is placed with zero items."""


class RestaurantAtCapacityError(FoodExpressError):
    """Raised when a restaurant queue reaches capacity_per_hour."""


class RiderUnavailableError(FoodExpressError):
    """Raised when assigning an order to a rider whose status is not AVAILABLE."""


class InvalidMenuItemError(FoodExpressError):
    """Raised when an order references a menu item from a different restaurant."""


class OrderNotFoundError(FoodExpressError):
    """Raised when looking up an order ID that does not exist."""


class PaymentDeclinedError(FoodExpressError):
    """Raised when payment fails at checkout."""


class DeliveryTimeoutError(FoodExpressError):
    """Raised when an order remains undelivered past the maximum delivery window."""