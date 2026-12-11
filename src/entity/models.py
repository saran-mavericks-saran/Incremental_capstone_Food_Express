from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from src.exception.custom_exceptions import (
    EmptyOrderError,
    RestaurantAtCapacityError,
    RiderUnavailableError,
)


@dataclass(frozen=True)
class Coordinate:
    """Immutable value type representing a geographic location."""
    latitude: float
    longitude: float


class Person(ABC):
    def __init__(self, first_name: str = "", last_name: str = "", phone: str = "N/A"):
        self._first_name = first_name
        self._last_name = last_name
        self.phone = phone

    @property
    def first_name(self) -> str:
        return self._first_name

    @first_name.setter
    def first_name(self, value: str):
        self._first_name = value

    @property
    def last_name(self) -> str:
        return self._last_name

    @last_name.setter
    def last_name(self, value: str):
        self._last_name = value

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str):
        if not value or not value.strip():
            raise ValueError("Phone number must be non-blank.")
        self._phone = value.strip()

    def get_full_name(self) -> str:
        return f"{self._first_name} {self._last_name}".strip()

    @abstractmethod
    def get_role_summary(self) -> str:
        pass


class Customer(Person):
    def __init__(
        self,
        customer_id: int = 0,
        first_name: str = "",
        last_name: str = "",
        phone: str = "0000000000",
        address: str = "",
        order_history: list | None = None,
    ):
        super().__init__(first_name, last_name, phone)
        self._customer_id = customer_id
        self._address = address
        self._order_history = order_history if order_history is not None else []

    @property
    def customer_id(self) -> int:
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value: int):
        self._customer_id = value

    @property
    def address(self) -> str:
        return self._address

    @address.setter
    def address(self, value: str):
        self._address = value

    @property
    def order_history(self) -> list:
        return self._order_history

    def place_order(self, order) -> None:
        self._order_history.append(order)

    def get_role_summary(self) -> str:
        return f"Customer #{self._customer_id}: {self.get_full_name()} ({self._address})"


class Rider(Person):
    def __init__(
        self,
        rider_id: int = 0,
        first_name: str = "",
        last_name: str = "",
        vehicle_type: str = "",
        status: str = "OFFLINE",
        phone: str = "N/A",
        current_order=None,
        idle_minutes: int = 0,
    ):
        super().__init__(first_name, last_name, phone)
        self._rider_id = rider_id
        self._vehicle_type = vehicle_type
        self._status = status.upper()
        self._current_order = current_order
        self._idle_minutes = idle_minutes

    @property
    def rider_id(self) -> int:
        return self._rider_id

    @rider_id.setter
    def rider_id(self, value: int):
        self._rider_id = value

    @property
    def vehicle_type(self) -> str:
        return self._vehicle_type

    @vehicle_type.setter
    def vehicle_type(self, value: str):
        self._vehicle_type = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        self._status = value.upper()

    @property
    def current_order(self):
        return self._current_order

    @property
    def idle_minutes(self) -> int:
        return self._idle_minutes

    def accept_order(self, order) -> None:
        if self._status != "AVAILABLE":
            raise RiderUnavailableError(
                f"Rider {self.get_full_name()} is not AVAILABLE (current status: {self._status})."
            )
        self._current_order = order
        self._status = "BUSY"

    def complete_delivery(self) -> None:
        if self._current_order is not None:
            self._current_order.mark_delivered()
            self._current_order = None
        self._status = "AVAILABLE"

    def get_role_summary(self) -> str:
        return f"Rider #{self._rider_id}: {self.get_full_name()} [{self._vehicle_type}] - {self._status}"


class MenuItem:
    def __init__(
        self,
        item_id: int = 0,
        restaurant_id: int = 0,
        item_name: str = "",
        price: float = 0.0,
    ):
        self._item_id = item_id
        self._restaurant_id = restaurant_id
        self._item_name = item_name
        self.price = price

    @property
    def item_id(self) -> int:
        return self._item_id

    @property
    def restaurant_id(self) -> int:
        return self._restaurant_id

    @property
    def item_name(self) -> str:
        return self._item_name

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float):
        if value < 0:
            raise ValueError("Price must be non-negative.")
        self._price = float(value)

    def update_price(self, new_price: float) -> None:
        self.price = new_price


class Restaurant:
    def __init__(
        self,
        restaurant_id: int = 0,
        name: str = "",
        cuisine: str = "",
        city: str = "",
        capacity_per_hour: int = 10,
        menu: list[MenuItem] | None = None,
        current_queue_size: int = 0,
    ):
        self._restaurant_id = restaurant_id
        self._name = name
        self._cuisine = cuisine
        self._city = city
        self._capacity_per_hour = capacity_per_hour
        self._menu = menu if menu is not None else []
        self._current_queue_size = current_queue_size

    @property
    def restaurant_id(self) -> int:
        return self._restaurant_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def cuisine(self) -> str:
        return self._cuisine

    @property
    def city(self) -> str:
        return self._city

    @property
    def capacity_per_hour(self) -> int:
        return self._capacity_per_hour

    @property
    def menu(self) -> list[MenuItem]:
        return self._menu

    @property
    def current_queue_size(self) -> int:
        return self._current_queue_size

    def is_at_capacity(self) -> bool:
        return self._current_queue_size >= self._capacity_per_hour

    def accept_order(self, order) -> None:
        if self.is_at_capacity():
            raise RestaurantAtCapacityError(
                f"Restaurant '{self._name}' has reached its hourly capacity ({self._capacity_per_hour})."
            )
        self._current_queue_size += 1


class OrderItem:
    def __init__(
        self,
        order_item_id: int = 0,
        order_id: int = 0,
        menu_item: MenuItem | None = None,
        quantity: int = 1,
        item_id: int = 0,
    ):
        self._order_item_id = order_item_id
        self._order_id = order_id
        self._menu_item = menu_item
        self._item_id = menu_item.item_id if menu_item else item_id
        self.quantity = quantity

    @property
    def order_item_id(self) -> int:
        return self._order_item_id

    @property
    def order_id(self) -> int:
        return self._order_id

    @property
    def menu_item(self) -> MenuItem | None:
        return self._menu_item

    @property
    def item_id(self) -> int:
        return self._menu_item.item_id if self._menu_item else self._item_id

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int):
        if value <= 0:
            raise ValueError("Quantity must be greater than zero.")
        self._quantity = value

    def subtotal(self) -> float:
        return self._menu_item.price * self._quantity if self._menu_item else 0.0


class Order:
    def __init__(
        self,
        order_id: int = 0,
        customer_id: int = 0,
        restaurant_id: int = 0,
        rider_id: int | None = None,
        order_date: datetime | None = None,
        status: str = "Placed",
        total_amount: float = 0.0,
        customer: Customer | None = None,
        restaurant: Restaurant | None = None,
        rider: Rider | None = None,
        items: list[OrderItem] | None = None,
        delivered_at: datetime | None = None,
    ):
        if items is not None and len(items) == 0:
            raise EmptyOrderError("An order must contain at least one item.")
        self._order_id = order_id
        self._customer = customer
        self._restaurant = restaurant
        self._rider = rider
        self._customer_id = customer.customer_id if customer else customer_id
        self._restaurant_id = restaurant.restaurant_id if restaurant else restaurant_id
        self._rider_id = rider.rider_id if rider else rider_id
        self._order_date = order_date or datetime.now()
        self._status = status
        self._items = items if items is not None else []
        self._total_amount = total_amount if total_amount > 0 else self.calculate_total()
        self._delivered_at = delivered_at

    @property
    def order_id(self) -> int:
        return self._order_id

    @property
    def customer_id(self) -> int:
        return self._customer.customer_id if self._customer else self._customer_id

    @property
    def restaurant_id(self) -> int:
        return self._restaurant.restaurant_id if self._restaurant else self._restaurant_id

    @property
    def rider_id(self) -> int | None:
        return self._rider.rider_id if self._rider else self._rider_id

    @property
    def order_date(self) -> datetime:
        return self._order_date

    @property
    def delivered_at(self) -> datetime | None:
        return self._delivered_at

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        self._status = value

    @property
    def total_amount(self) -> float:
        return self._total_amount

    @property
    def items(self) -> list[OrderItem]:
        return self._items

    @property
    def rider(self) -> Rider | None:
        return self._rider

    def calculate_total(self) -> float:
        self._total_amount = sum(item.subtotal() for item in self._items)
        return self._total_amount

    def assign_rider(self, rider: Rider) -> None:
        if rider.status != "AVAILABLE":
            raise RiderUnavailableError(f"Cannot assign rider {rider.get_full_name()}: status is {rider.status}.")
        rider.accept_order(self)
        self._rider = rider
        self._rider_id = rider.rider_id
        self._status = "Assigned"

    def mark_delivered(self) -> None:
        self._status = "Delivered"
        self._delivered_at = datetime.now()