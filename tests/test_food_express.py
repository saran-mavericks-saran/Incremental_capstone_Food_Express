import unittest
from datetime import datetime, timedelta
from unittest.mock import MagicMock

from src.entity.models import Customer, Restaurant, MenuItem, Rider, Order, OrderItem
from src.dao.interfaces import IOrderService
from src.dao.services import (
    OrderWorkflowService,
    DispatchService,
    PaymentService,
    DeliveryMonitorService,
)
from src.dao.report_generator import ReportGenerator
from src.exception.custom_exceptions import (
    EmptyOrderError,
    RestaurantAtCapacityError,
    RiderUnavailableError,
    InvalidMenuItemError,
    OrderNotFoundError,
    PaymentDeclinedError,
    DeliveryTimeoutError,
)


class TestFoodExpress(unittest.TestCase):
    def setUp(self):
        self.customer = Customer(1, "Priya", "Nair", "9876543210", "Anna Nagar")
        self.restaurant = Restaurant(10, "Spice Hub", "Indian", "Chennai", capacity_per_hour=2)
        self.item = MenuItem(100, 10, "Biryani", 250.0)
        self.other_item = MenuItem(200, 99, "Sushi", 450.0)
        self.available_rider = Rider(5, "Arjun", "Das", "Bike", "AVAILABLE", idle_minutes=45)
        self.busy_rider = Rider(6, "Karan", "Verma", "Scooter", "BUSY", idle_minutes=0)
        self.mock_order_dao = MagicMock(spec=IOrderService)
        self.mock_order_dao.add_order.return_value = 501
        self.workflow = OrderWorkflowService(self.mock_order_dao)

    def test_tc01_empty_order_raises(self):
        with self.assertRaises(EmptyOrderError):
            Order(1, customer=self.customer, restaurant=self.restaurant, items=[])

    def test_tc01_non_empty_order_succeeds(self):
        order = Order(1, customer=self.customer, restaurant=self.restaurant, items=[OrderItem(1, 1, self.item, 1)])
        self.assertEqual(order.calculate_total(), 250.0)

    def test_tc02_restaurant_at_capacity_raises(self):
        full_rest = Restaurant(10, "Spice Hub", "Indian", "Chennai", capacity_per_hour=1, current_queue_size=1)
        order = Order(1, customer=self.customer, restaurant=full_rest, items=[OrderItem(1, 1, self.item, 1)])
        with self.assertRaises(RestaurantAtCapacityError):
            self.workflow.place_order(order, full_rest)

    def test_tc02_restaurant_under_capacity_succeeds(self):
        order = Order(1, customer=self.customer, restaurant=self.restaurant, items=[OrderItem(1, 1, self.item, 1)])
        self.assertEqual(self.workflow.place_order(order, self.restaurant), 501)

    def test_tc03_assign_busy_rider_raises(self):
        order = Order(1, customer=self.customer, restaurant=self.restaurant, items=[OrderItem(1, 1, self.item, 1)])
        with self.assertRaises(RiderUnavailableError):
            DispatchService().assign_rider(order, self.busy_rider)

    def test_tc03_assign_available_rider_succeeds(self):
        order = Order(1, customer=self.customer, restaurant=self.restaurant, items=[OrderItem(1, 1, self.item, 1)])
        DispatchService().assign_rider(order, self.available_rider)
        self.assertEqual(self.available_rider.status, "BUSY")

    def test_tc04_item_from_wrong_restaurant_raises(self):
        order = Order(1, customer=self.customer, restaurant=self.restaurant, items=[OrderItem(1, 1, self.other_item, 1)])
        with self.assertRaises(InvalidMenuItemError):
            self.workflow.place_order(order, self.restaurant)

    def test_tc04_item_from_matching_restaurant_succeeds(self):
        order = Order(1, customer=self.customer, restaurant=self.restaurant, items=[OrderItem(1, 1, self.item, 2)])
        self.assertEqual(self.workflow.place_order(order, self.restaurant), 501)

    def test_tc05_payment_declined_raises_and_holds_order(self):
        order = Order(1, customer=self.customer, restaurant=self.restaurant, items=[OrderItem(1, 1, self.item, 1)])
        with self.assertRaises(PaymentDeclinedError):
            self.workflow.place_order(order, self.restaurant, payment_succeeded=False)
        self.assertEqual(order.status, "PendingPayment")
        self.mock_order_dao.add_order.assert_not_called()

    def test_tc05_payment_success_does_not_raise(self):
        order = Order(1, customer=self.customer, restaurant=self.restaurant, items=[OrderItem(1, 1, self.item, 1)])
        self.assertTrue(PaymentService().charge(order, payment_succeeded=True))

    def test_tc06_delivery_timeout_raises(self):
        old_order = Order(
            99, 1, 10, order_date=datetime.now() - timedelta(minutes=60), status="Assigned", total_amount=250.0
        )
        with self.assertRaises(DeliveryTimeoutError):
            DeliveryMonitorService().check_timeouts([old_order], max_window_minutes=45)

    def test_tc06_recent_order_no_timeout(self):
        recent_order = Order(100, 1, 10, order_date=datetime.now() - timedelta(minutes=10), status="Assigned")
        DeliveryMonitorService().check_timeouts([recent_order], max_window_minutes=45)

    def test_tc07_order_not_found_raises_with_message(self):
        self.mock_order_dao.get_order_by_id.side_effect = OrderNotFoundError("Order with ID 9999 was not found.")
        with self.assertRaises(OrderNotFoundError) as ctx:
            self.mock_order_dao.get_order_by_id(9999)
        self.assertEqual(str(ctx.exception), "Order with ID 9999 was not found.")

    def test_tc07_existing_order_found(self):
        expected = Order(1, 1, 10)
        self.mock_order_dao.get_order_by_id.return_value = expected
        self.assertEqual(self.mock_order_dao.get_order_by_id(1).order_id, 1)

    def test_tc08_idle_riders_and_frequent_customers_normal(self):
        idle = ReportGenerator.get_idle_riders([self.available_rider, self.busy_rider], idle_threshold_minutes=30)
        self.assertEqual([r.rider_id for r in idle], [5])
        orders = [Order(i, customer_id=1, restaurant_id=10) for i in range(4)] + [Order(5, customer_id=2, restaurant_id=10)]
        self.assertEqual(ReportGenerator.get_frequent_customers(orders, min_orders=3), {1: 4})

    def test_tc08_idle_riders_and_frequent_customers_empty(self):
        self.assertEqual(ReportGenerator.get_idle_riders([]), [])
        self.assertEqual(ReportGenerator.get_frequent_customers([], min_orders=2), {})

    def test_tc09_top_selling_and_revenue(self):
        items = [OrderItem(1, 1, self.item, 3), OrderItem(2, 2, self.item, 2), OrderItem(3, 2, self.other_item, 1)]
        self.assertEqual(ReportGenerator.get_top_selling_items(items, 1), [(100, 5)])
        orders = [Order(1, 1, 10, total_amount=300.0), Order(2, 1, 10, total_amount=200.0)]
        self.assertEqual(ReportGenerator.get_revenue_by_restaurant(orders), {10: 500.0})

    def test_tc09_avg_delivery_time_handles_undelivered_restaurant(self):
        now = datetime.now()
        delivered = Order(1, 1, 10, order_date=now - timedelta(minutes=30), status="Delivered", delivered_at=now)
        undelivered = Order(2, 1, 20, order_date=now - timedelta(minutes=15), status="Placed", delivered_at=None)
        result = ReportGenerator.get_average_delivery_time_by_restaurant([delivered, undelivered])
        self.assertAlmostEqual(result[10], 30.0, delta=0.1)
        self.assertNotIn(20, result)

    def test_tc10_place_order_calls_dao_once_without_db(self):
        order = Order(1, customer=self.customer, restaurant=self.restaurant, items=[OrderItem(1, 1, self.item, 2)])
        new_id = self.workflow.place_order(order, self.restaurant)
        self.assertEqual(new_id, 501)
        self.mock_order_dao.add_order.assert_called_once_with(order)

    def test_boundary_menu_item_price_validation(self):
        cases = [(-10.0, False), (-0.01, False), (0.0, True), (99.99, True)]
        for price, is_valid in cases:
            with self.subTest(price=price):
                if is_valid:
                    m = MenuItem(1, 10, "Test", price)
                    self.assertEqual(m.price, price)
                else:
                    with self.assertRaises(ValueError):
                        MenuItem(1, 10, "Test", price)


if __name__ == "__main__":
    unittest.main()