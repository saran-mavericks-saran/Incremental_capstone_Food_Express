from datetime import datetime, timedelta
from src.dao.interfaces import (
    ICustomerService,
    IRestaurantService,
    IMenuItemService,
    IRiderService,
    IOrderService,
    IOrderItemService,
)
from src.dao.database_context import DatabaseContext
from src.util.db_connection import DBConnection
from src.entity.models import Customer, Restaurant, MenuItem, Rider, Order, OrderItem
from src.exception.custom_exceptions import (
    EmptyOrderError,
    RestaurantAtCapacityError,
    RiderUnavailableError,
    InvalidMenuItemError,
    OrderNotFoundError,
    PaymentDeclinedError,
    DeliveryTimeoutError,
)


class CustomerService(ICustomerService):
    connection = None

    def __init__(self, context: DatabaseContext | None = None):
        CustomerService.connection = context.connection if context else DBConnection.get_connection()
        self._ctx = context or DatabaseContext(CustomerService.connection)

    def get_customer_by_id(self, customer_id: int) -> Customer | None:
        row = self._ctx.fetch_one("SELECT * FROM Customer WHERE CustomerID = ?", (customer_id,))
        return (
            Customer(row["CustomerID"], row["FirstName"], row["LastName"], row["Phone"], row["Address"])
            if row
            else None
        )

    def get_all_customers(self) -> list[Customer]:
        rows = self._ctx.fetch_all("SELECT * FROM Customer")
        return [
            Customer(r["CustomerID"], r["FirstName"], r["LastName"], r["Phone"], r["Address"])
            for r in rows
        ]

    def add_customer(self, customer: Customer) -> int:
        sql = (
            "INSERT INTO Customer (FirstName, LastName, Phone, Address) "
            "OUTPUT INSERTED.CustomerID VALUES (?, ?, ?, ?)"
        )
        return self._ctx.insert(sql, (customer.first_name, customer.last_name, customer.phone, customer.address))

    def update_customer(self, customer: Customer) -> bool:
        sql = "UPDATE Customer SET FirstName=?, LastName=?, Phone=?, Address=? WHERE CustomerID=?"
        return self._ctx.execute(
            sql, (customer.first_name, customer.last_name, customer.phone, customer.address, customer.customer_id)
        ) > 0

    def delete_customer(self, customer_id: int) -> bool:
        return self._ctx.execute("DELETE FROM Customer WHERE CustomerID=?", (customer_id,)) > 0


class RestaurantService(IRestaurantService):
    connection = None

    def __init__(self, context: DatabaseContext | None = None):
        RestaurantService.connection = context.connection if context else DBConnection.get_connection()
        self._ctx = context or DatabaseContext(RestaurantService.connection)

    def get_restaurant_by_id(self, restaurant_id: int) -> Restaurant | None:
        row = self._ctx.fetch_one("SELECT * FROM Restaurant WHERE RestaurantID = ?", (restaurant_id,))
        return (
            Restaurant(row["RestaurantID"], row["Name"], row["Cuisine"], row["City"], row["CapacityPerHour"])
            if row
            else None
        )

    def get_all_restaurants(self) -> list[Restaurant]:
        rows = self._ctx.fetch_all("SELECT * FROM Restaurant")
        return [
            Restaurant(r["RestaurantID"], r["Name"], r["Cuisine"], r["City"], r["CapacityPerHour"])
            for r in rows
        ]

    def add_restaurant(self, restaurant: Restaurant) -> int:
        sql = (
            "INSERT INTO Restaurant (Name, Cuisine, City, CapacityPerHour) "
            "OUTPUT INSERTED.RestaurantID VALUES (?, ?, ?, ?)"
        )
        return self._ctx.insert(sql, (restaurant.name, restaurant.cuisine, restaurant.city, restaurant.capacity_per_hour))

    def update_restaurant(self, restaurant: Restaurant) -> bool:
        sql = "UPDATE Restaurant SET Name=?, Cuisine=?, City=?, CapacityPerHour=? WHERE RestaurantID=?"
        return self._ctx.execute(
            sql,
            (restaurant.name, restaurant.cuisine, restaurant.city, restaurant.capacity_per_hour, restaurant.restaurant_id),
        ) > 0

    def delete_restaurant(self, restaurant_id: int) -> bool:
        return self._ctx.execute("DELETE FROM Restaurant WHERE RestaurantID=?", (restaurant_id,)) > 0


class MenuItemService(IMenuItemService):
    connection = None

    def __init__(self, context: DatabaseContext | None = None):
        MenuItemService.connection = context.connection if context else DBConnection.get_connection()
        self._ctx = context or DatabaseContext(MenuItemService.connection)

    def get_menu_item_by_id(self, menu_item_id: int) -> MenuItem | None:
        row = self._ctx.fetch_one("SELECT * FROM MenuItem WHERE ItemID = ?", (menu_item_id,))
        return (
            MenuItem(row["ItemID"], row["RestaurantID"], row["ItemName"], float(row["Price"]))
            if row
            else None
        )

    def get_all_menu_items(self) -> list[MenuItem]:
        rows = self._ctx.fetch_all("SELECT * FROM MenuItem")
        return [
            MenuItem(r["ItemID"], r["RestaurantID"], r["ItemName"], float(r["Price"]))
            for r in rows
        ]

    def add_menu_item(self, menu_item: MenuItem) -> int:
        sql = "INSERT INTO MenuItem (RestaurantID, ItemName, Price) OUTPUT INSERTED.ItemID VALUES (?, ?, ?)"
        return self._ctx.insert(sql, (menu_item.restaurant_id, menu_item.item_name, menu_item.price))

    def update_menu_item(self, menu_item: MenuItem) -> bool:
        sql = "UPDATE MenuItem SET RestaurantID=?, ItemName=?, Price=? WHERE ItemID=?"
        return self._ctx.execute(
            sql, (menu_item.restaurant_id, menu_item.item_name, menu_item.price, menu_item.item_id)
        ) > 0

    def delete_menu_item(self, menu_item_id: int) -> bool:
        return self._ctx.execute("DELETE FROM MenuItem WHERE ItemID=?", (menu_item_id,)) > 0


class RiderService(IRiderService):
    connection = None

    def __init__(self, context: DatabaseContext | None = None):
        RiderService.connection = context.connection if context else DBConnection.get_connection()
        self._ctx = context or DatabaseContext(RiderService.connection)

    def get_rider_by_id(self, rider_id: int) -> Rider | None:
        row = self._ctx.fetch_one("SELECT * FROM Rider WHERE RiderID = ?", (rider_id,))
        return (
            Rider(row["RiderID"], row["FirstName"], row["LastName"], row["VehicleType"], row["Status"])
            if row
            else None
        )

    def get_all_riders(self) -> list[Rider]:
        rows = self._ctx.fetch_all("SELECT * FROM Rider")
        return [
            Rider(r["RiderID"], r["FirstName"], r["LastName"], r["VehicleType"], r["Status"])
            for r in rows
        ]

    def add_rider(self, rider: Rider) -> int:
        sql = "INSERT INTO Rider (FirstName, LastName, VehicleType, Status) OUTPUT INSERTED.RiderID VALUES (?, ?, ?, ?)"
        return self._ctx.insert(sql, (rider.first_name, rider.last_name, rider.vehicle_type, rider.status))

    def update_rider(self, rider: Rider) -> bool:
        sql = "UPDATE Rider SET FirstName=?, LastName=?, VehicleType=?, Status=? WHERE RiderID=?"
        return self._ctx.execute(
            sql, (rider.first_name, rider.last_name, rider.vehicle_type, rider.status, rider.rider_id)
        ) > 0

    def delete_rider(self, rider_id: int) -> bool:
        return self._ctx.execute("DELETE FROM Rider WHERE RiderID=?", (rider_id,)) > 0


class OrderService(IOrderService):
    connection = None

    def __init__(self, context: DatabaseContext | None = None):
        OrderService.connection = context.connection if context else DBConnection.get_connection()
        self._ctx = context or DatabaseContext(OrderService.connection)

    def get_order_by_id(self, order_id: int) -> Order:
        row = self._ctx.fetch_one("SELECT * FROM Orders WHERE OrderID = ?", (order_id,))
        if not row:
            raise OrderNotFoundError(f"Order with ID {order_id} was not found.")
        return Order(
            order_id=row["OrderID"],
            customer_id=row["CustomerID"],
            restaurant_id=row["RestaurantID"],
            rider_id=row["RiderID"],
            order_date=row["OrderDate"],
            status=row["Status"],
            total_amount=float(row["TotalAmount"]),
        )

    def get_all_orders(self) -> list[Order]:
        rows = self._ctx.fetch_all("SELECT * FROM Orders")
        return [
            Order(
                order_id=r["OrderID"],
                customer_id=r["CustomerID"],
                restaurant_id=r["RestaurantID"],
                rider_id=r["RiderID"],
                order_date=r["OrderDate"],
                status=r["Status"],
                total_amount=float(r["TotalAmount"]),
            )
            for r in rows
        ]

    def add_order(self, order: Order) -> int:
        sql = (
            "INSERT INTO Orders (CustomerID, RestaurantID, RiderID, OrderDate, Status, TotalAmount) "
            "OUTPUT INSERTED.OrderID VALUES (?, ?, ?, ?, ?, ?)"
        )
        return self._ctx.insert(
            sql,
            (
                order.customer_id,
                order.restaurant_id,
                order.rider_id,
                order.order_date,
                order.status,
                order.total_amount,
            ),
        )

    def update_order(self, order: Order) -> bool:
        sql = "UPDATE Orders SET CustomerID=?, RestaurantID=?, RiderID=?, Status=?, TotalAmount=? WHERE OrderID=?"
        return self._ctx.execute(
            sql,
            (
                order.customer_id,
                order.restaurant_id,
                order.rider_id,
                order.status,
                order.total_amount,
                order.order_id,
            ),
        ) > 0

    def delete_order(self, order_id: int) -> bool:
        return self._ctx.execute("DELETE FROM Orders WHERE OrderID=?", (order_id,)) > 0


class OrderItemService(IOrderItemService):
    connection = None

    def __init__(self, context: DatabaseContext | None = None):
        OrderItemService.connection = context.connection if context else DBConnection.get_connection()
        self._ctx = context or DatabaseContext(OrderItemService.connection)

    def get_order_item_by_id(self, order_item_id: int) -> OrderItem | None:
        row = self._ctx.fetch_one("SELECT * FROM OrderItem WHERE OrderItemID = ?", (order_item_id,))
        return (
            OrderItem(row["OrderItemID"], row["OrderID"], None, row["Quantity"], row["ItemID"])
            if row
            else None
        )

    def get_all_order_items(self) -> list[OrderItem]:
        rows = self._ctx.fetch_all("SELECT * FROM OrderItem")
        return [
            OrderItem(r["OrderItemID"], r["OrderID"], None, r["Quantity"], r["ItemID"])
            for r in rows
        ]

    def add_order_item(self, order_item: OrderItem) -> int:
        sql = "INSERT INTO OrderItem (OrderID, ItemID, Quantity) OUTPUT INSERTED.OrderItemID VALUES (?, ?, ?)"
        return self._ctx.insert(sql, (order_item.order_id, order_item.item_id, order_item.quantity))

    def update_order_item(self, order_item: OrderItem) -> bool:
        sql = "UPDATE OrderItem SET OrderID=?, ItemID=?, Quantity=? WHERE OrderItemID=?"
        return self._ctx.execute(
            sql, (order_item.order_id, order_item.item_id, order_item.quantity, order_item.order_item_id)
        ) > 0

    def delete_order_item(self, order_item_id: int) -> bool:
        return self._ctx.execute("DELETE FROM OrderItem WHERE OrderItemID=?", (order_item_id,)) > 0


# --- Domain Workflow Services ---

class PaymentService:
    def charge(self, order: Order, payment_succeeded: bool = True) -> bool:
        if not payment_succeeded:
            order.status = "PendingPayment"
            raise PaymentDeclinedError(f"Payment declined for Order #{order.order_id}.")
        return True


class DispatchService:
    def assign_rider(self, order: Order, rider: Rider) -> None:
        if rider.status != "AVAILABLE":
            raise RiderUnavailableError(f"Rider #{rider.rider_id} is {rider.status}, not AVAILABLE.")
        order.assign_rider(rider)


class DeliveryMonitorService:
    def check_timeouts(self, orders: list[Order], max_window_minutes: int = 45) -> None:
        now = datetime.now()
        for order in orders:
            if order.status != "Delivered" and (now - order.order_date) > timedelta(minutes=max_window_minutes):
                raise DeliveryTimeoutError(
                    f"Order #{order.order_id} exceeded max delivery window of {max_window_minutes} mins."
                )


class OrderWorkflowService:
    def __init__(self, order_dao: IOrderService, payment_service: PaymentService | None = None):
        self._order_dao = order_dao
        self._payment_service = payment_service or PaymentService()

    def place_order(self, order: Order, restaurant: Restaurant, payment_succeeded: bool = True) -> int:
        if not order.items:
            raise EmptyOrderError("Order must contain at least one item.")
        if restaurant.is_at_capacity():
            raise RestaurantAtCapacityError(
                f"Restaurant '{restaurant.name}' is at hourly capacity ({restaurant.capacity_per_hour})."
            )
        for oi in order.items:
            if oi.menu_item and oi.menu_item.restaurant_id != restaurant.restaurant_id:
                raise InvalidMenuItemError(
                    f"MenuItem #{oi.menu_item.item_id} does not belong to Restaurant #{restaurant.restaurant_id}."
                )
        self._payment_service.charge(order, payment_succeeded=payment_succeeded)
        restaurant.accept_order(order)
        order.calculate_total()
        return self._order_dao.add_order(order)