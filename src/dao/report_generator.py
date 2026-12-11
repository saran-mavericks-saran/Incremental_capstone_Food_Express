from collections import defaultdict
from src.entity.models import Order, OrderItem, Rider


class ReportGenerator:
    @staticmethod
    def get_top_selling_items(items: list[OrderItem], top_n: int = 5) -> list[tuple[int, int]]:
        if not items or top_n <= 0:
            return []
        totals: dict[int, int] = defaultdict(int)
        for oi in items:
            totals[oi.item_id] += oi.quantity
        return sorted(totals.items(), key=lambda x: x[1], reverse=True)[:top_n]

    @staticmethod
    def get_busiest_restaurants(orders: list[Order], top_n: int = 5) -> list[tuple[int, int]]:
        if not orders or top_n <= 0:
            return []
        counts: dict[int, int] = defaultdict(int)
        for o in orders:
            counts[o.restaurant_id] += 1
        return sorted(counts.items(), key=lambda x: x[1], reverse=True)[:top_n]

    @staticmethod
    def get_average_delivery_time_by_restaurant(orders: list[Order]) -> dict[int, float]:
        if not orders:
            return {}
        durations: dict[int, list[float]] = defaultdict(list)
        for o in orders:
            if o.status == "Delivered" and o.delivered_at and o.order_date:
                mins = (o.delivered_at - o.order_date).total_seconds() / 60.0
                durations[o.restaurant_id].append(mins)
        return {
            rest_id: round(sum(times) / len(times), 2)
            for rest_id, times in durations.items()
            if len(times) > 0
        }

    @staticmethod
    def get_idle_riders(riders: list[Rider], idle_threshold_minutes: int = 30) -> list[Rider]:
        if not riders:
            return []
        return [r for r in riders if r.status == "AVAILABLE" and r.idle_minutes > idle_threshold_minutes]

    @staticmethod
    def get_revenue_by_restaurant(orders: list[Order]) -> dict[int, float]:
        if not orders:
            return {}
        revenue: dict[int, float] = defaultdict(float)
        for o in orders:
            revenue[o.restaurant_id] += o.total_amount
        return {rest_id: round(total, 2) for rest_id, total in revenue.items()}

    @staticmethod
    def get_frequent_customers(orders: list[Order], min_orders: int = 3) -> dict[int, int]:
        if not orders:
            return {}
        counts: dict[int, int] = defaultdict(int)
        for o in orders:
            counts[o.customer_id] += 1
        return {cid: cnt for cid, cnt in counts.items() if cnt > min_orders}