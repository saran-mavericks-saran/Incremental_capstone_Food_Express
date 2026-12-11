import asyncio
from src.dao.services import (
    CustomerService,
    RestaurantService,
    MenuItemService,
    RiderService,
    OrderService,
    OrderItemService,
)
from src.dao.report_generator import ReportGenerator
from src.dao.concurrency_service import ConcurrencyService
from src.entity.models import Customer, Restaurant, MenuItem, Rider, Order, OrderItem, Person
from src.exception.custom_exceptions import FoodExpressError
from src.util.db_connection import DBConnection


class MainModule:
    def __init__(self):
        self.customer_svc = CustomerService()
        self.restaurant_svc = RestaurantService()
        self.menu_svc = MenuItemService()
        self.rider_svc = RiderService()
        self.order_svc = OrderService()
        self.order_item_svc = OrderItemService()

    def run(self):
        try:
            while True:
                print("\n========== FOODEXPRESS PLATFORM ==========")
                print("1. Customer Operations")
                print("2. Restaurant Operations")
                print("3. Menu Item Operations")
                print("4. Rider Operations")
                print("5. Order Operations")
                print("6. Order Item Operations")
                print("7. Domain Operations & Polymorphism Demo")
                print("8. Analytics & Reports")
                print("9. Concurrency Demo")
                print("0. Exit")
                choice = input("Select an option: ").strip()

                try:
                    if choice == "1":
                        self._customer_menu()
                    elif choice == "2":
                        self._restaurant_menu()
                    elif choice == "3":
                        self._menu_item_menu()
                    elif choice == "4":
                        self._rider_menu()
                    elif choice == "5":
                        self._order_menu()
                    elif choice == "6":
                        self._order_item_menu()
                    elif choice == "7":
                        self._domain_demo()
                    elif choice == "8":
                        self._reports_menu()
                    elif choice == "9":
                        asyncio.run(self._concurrency_demo())
                    elif choice == "0":
                        print("Goodbye!")
                        break
                    else:
                        print("Invalid option. Please choose 0–9.")
                except (FoodExpressError, ValueError) as e:
                    print(f"[Error] {e}")
                except Exception as e:
                    print(f"[Unexpected Error] {e}")
        finally:
            DBConnection.close_connection()

    def _customer_menu(self):
        print("\n1.GetById  2.GetAll  3.Add  4.Update  5.Delete")
        op = input("Action: ").strip()
        if op == "1":
            c = self.customer_svc.get_customer_by_id(int(input("Customer ID: ")))
            print(c.get_role_summary() if c else "Customer not found.")
        elif op == "2":
            for c in self.customer_svc.get_all_customers():
                print(c.get_role_summary())
        elif op == "3":
            cid = self.customer_svc.add_customer(
                Customer(0, input("First Name: "), input("Last Name: "), input("Phone: "), input("Address: "))
            )
            print(f"Added Customer ID: {cid}")
        elif op == "4":
            ok = self.customer_svc.update_customer(
                Customer(int(input("ID: ")), input("First Name: "), input("Last Name: "), input("Phone: "), input("Address: "))
            )
            print("Updated." if ok else "Customer not found.")
        elif op == "5":
            print("Deleted." if self.customer_svc.delete_customer(int(input("Customer ID: "))) else "Not found.")

    def _restaurant_menu(self):
        print("\n1.GetById  2.GetAll  3.Add  4.Update  5.Delete")
        op = input("Action: ").strip()
        if op == "1":
            r = self.restaurant_svc.get_restaurant_by_id(int(input("Restaurant ID: ")))
            print(f"#{r.restaurant_id} {r.name} ({r.cuisine}, {r.city})" if r else "Not found.")
        elif op == "2":
            for r in self.restaurant_svc.get_all_restaurants():
                print(f"#{r.restaurant_id} {r.name} | {r.cuisine} | {r.city} | Cap: {r.capacity_per_hour}")
        elif op == "3":
            rid = self.restaurant_svc.add_restaurant(
                Restaurant(0, input("Name: "), input("Cuisine: "), input("City: "), int(input("Capacity/hr: ")))
            )
            print(f"Added Restaurant ID: {rid}")
        elif op == "4":
            ok = self.restaurant_svc.update_restaurant(
                Restaurant(int(input("ID: ")), input("Name: "), input("Cuisine: "), input("City: "), int(input("Capacity/hr: ")))
            )
            print("Updated." if ok else "Not found.")
        elif op == "5":
            print("Deleted." if self.restaurant_svc.delete_restaurant(int(input("ID: "))) else "Not found.")

    def _menu_item_menu(self):
        print("\n1.GetById  2.GetAll  3.Add  4.Update  5.Delete")
        op = input("Action: ").strip()
        if op == "1":
            m = self.menu_svc.get_menu_item_by_id(int(input("Item ID: ")))
            print(f"#{m.item_id} {m.item_name} - {m.price:.2f}" if m else "Not found.")
        elif op == "2":
            for m in self.menu_svc.get_all_menu_items():
                print(f"#{m.item_id} (Rest #{m.restaurant_id}) {m.item_name} - {m.price:.2f}")
        elif op == "3":
            mid = self.menu_svc.add_menu_item(
                MenuItem(0, int(input("Restaurant ID: ")), input("Item Name: "), float(input("Price: ")))
            )
            print(f"Added MenuItem ID: {mid}")
        elif op == "4":
            ok = self.menu_svc.update_menu_item(
                MenuItem(int(input("Item ID: ")), int(input("Restaurant ID: ")), input("Item Name: "), float(input("Price: ")))
            )
            print("Updated." if ok else "Not found.")
        elif op == "5":
            print("Deleted." if self.menu_svc.delete_menu_item(int(input("Item ID: "))) else "Not found.")

    def _rider_menu(self):
        print("\n1.GetById  2.GetAll  3.Add  4.Update  5.Delete")
        op = input("Action: ").strip()
        if op == "1":
            r = self.rider_svc.get_rider_by_id(int(input("Rider ID: ")))
            print(r.get_role_summary() if r else "Not found.")
        elif op == "2":
            for r in self.rider_svc.get_all_riders():
                print(r.get_role_summary())
        elif op == "3":
            rid = self.rider_svc.add_rider(
                Rider(0, input("First Name: "), input("Last Name: "), input("Vehicle: "), input("Status: "))
            )
            print(f"Added Rider ID: {rid}")
        elif op == "4":
            ok = self.rider_svc.update_rider(
                Rider(int(input("ID: ")), input("First Name: "), input("Last Name: "), input("Vehicle: "), input("Status: "))
            )
            print("Updated." if ok else "Not found.")
        elif op == "5":
            print("Deleted." if self.rider_svc.delete_rider(int(input("ID: "))) else "Not found.")

    def _order_menu(self):
        print("\n1.GetById  2.GetAll  3.Add  4.Update  5.Delete")
        op = input("Action: ").strip()
        if op == "1":
            o = self.order_svc.get_order_by_id(int(input("Order ID: ")))
            print(f"Order #{o.order_id} | Cust #{o.customer_id} | Rest #{o.restaurant_id} | {o.status} | {o.total_amount:.2f}")
        elif op == "2":
            for o in self.order_svc.get_all_orders():
                print(f"Order #{o.order_id} | Rest #{o.restaurant_id} | {o.status} | {o.total_amount:.2f}")
        elif op == "3":
            oid = self.order_svc.add_order(
                Order(
                    customer_id=int(input("Customer ID: ")),
                    restaurant_id=int(input("Restaurant ID: ")),
                    rider_id=int(input("Rider ID: ")),
                    status="Placed",
                    total_amount=float(input("Total Amount: ")),
                )
            )
            print(f"Added Order ID: {oid}")
        elif op == "4":
            ok = self.order_svc.update_order(
                Order(
                    order_id=int(input("Order ID: ")),
                    customer_id=int(input("Customer ID: ")),
                    restaurant_id=int(input("Restaurant ID: ")),
                    rider_id=int(input("Rider ID: ")),
                    status=input("Status: "),
                    total_amount=float(input("Total Amount: ")),
                )
            )
            print("Updated." if ok else "Not found.")
        elif op == "5":
            print("Deleted." if self.order_svc.delete_order(int(input("Order ID: "))) else "Not found.")

    def _order_item_menu(self):
        print("\n1.GetById  2.GetAll  3.Add  4.Update  5.Delete")
        op = input("Action: ").strip()
        if op == "1":
            oi = self.order_item_svc.get_order_item_by_id(int(input("OrderItem ID: ")))
            print(f"#{oi.order_item_id} Order #{oi.order_id} Item #{oi.item_id} x{oi.quantity}" if oi else "Not found.")
        elif op == "2":
            for oi in self.order_item_svc.get_all_order_items():
                print(f"#{oi.order_item_id} Order #{oi.order_id} Item #{oi.item_id} x{oi.quantity}")
        elif op == "3":
            oiid = self.order_item_svc.add_order_item(
                OrderItem(0, int(input("Order ID: ")), None, int(input("Quantity: ")), int(input("Item ID: ")))
            )
            print(f"Added OrderItem ID: {oiid}")
        elif op == "4":
            ok = self.order_item_svc.update_order_item(
                OrderItem(int(input("ID: ")), int(input("Order ID: ")), None, int(input("Quantity: ")), int(input("Item ID: ")))
            )
            print("Updated." if ok else "Not found.")
        elif op == "5":
            print("Deleted." if self.order_item_svc.delete_order_item(int(input("ID: "))) else "Not found.")

    def _domain_demo(self):
        c = Customer(1, "Aarav", "Sharma", "9876543210", "12 MG Road")
        r = Rider(101, "Vikram", "Rao", "Scooter", "AVAILABLE", "9123456780")
        rest = Restaurant(10, "Urban Oven", "Italian", "Chennai", 5)
        item = MenuItem(1, 10, "Margherita", 299.0)
        order = Order(1001, customer=c, restaurant=rest, items=[OrderItem(1, 1001, item, 2)])
        rest.accept_order(order)
        c.place_order(order)
        order.assign_rider(r)
        people: list[Person] = [c, r]
        for p in people:
            print(p.get_role_summary())
        print(f"Calculated Order Total: {order.calculate_total():.2f}")
        r.complete_delivery()
        print(f"Post-Delivery Status -> Order: {order.status}, Rider: {r.status}")

    def _reports_menu(self):
        orders = self.order_svc.get_all_orders()
        items = self.order_item_svc.get_all_order_items()
        riders = self.rider_svc.get_all_riders()
        print("Top Selling Items:", ReportGenerator.get_top_selling_items(items, 5))
        print("Busiest Restaurants:", ReportGenerator.get_busiest_restaurants(orders, 5))
        print("Avg Delivery Time:", ReportGenerator.get_average_delivery_time_by_restaurant(orders))
        print("Idle Riders:", [r.get_full_name() for r in ReportGenerator.get_idle_riders(riders)])
        print("Revenue by Restaurant:", ReportGenerator.get_revenue_by_restaurant(orders))
        print("Frequent Customers (>2 orders):", ReportGenerator.get_frequent_customers(orders, 2))

    async def _concurrency_demo(self):
        riders = self.rider_svc.get_all_riders() or [
            Rider(1, "R1", "K", "Bike", "AVAILABLE"),
            Rider(2, "R2", "M", "Scooter", "AVAILABLE"),
        ]
        orders = self.order_svc.get_all_orders()[:3] or [Order(101, 1, 1), Order(102, 2, 2)]
        best = await ConcurrencyService.parallel_rider_matching(riders)
        if best:
            print(f"Best Rider Match: {best[0].get_full_name()} ({best[1]} km)")
        print("Fan-Out Confirmations:", await ConcurrencyService.multi_restaurant_order_fanout([1, 2, 3]))
        print("Recalculated ETAs (mins):", await ConcurrencyService.delivery_eta_recalculation(orders))
        print("Live Dashboard:", await ConcurrencyService.dashboard_load(1))


if __name__ == "__main__":
    MainModule().run()