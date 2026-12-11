import asyncio
import random
from datetime import datetime
from src.entity.models import Rider, Order


class ConcurrencyService:
    @staticmethod
    async def _evaluate_rider(rider: Rider) -> tuple[Rider, float]:
        await asyncio.sleep(0.2)
        return rider, round(random.uniform(0.5, 8.0), 2)

    @staticmethod
    async def parallel_rider_matching(riders: list[Rider]) -> tuple[Rider, float] | None:
        available = [r for r in riders if r.status == "AVAILABLE"]
        if not available:
            return None
        start = datetime.now()
        print(f"[Parallel Rider Matching] Start: {start.strftime('%H:%M:%S.%f')}")
        results = await asyncio.gather(*(ConcurrencyService._evaluate_rider(r) for r in available))
        best = min(results, key=lambda x: x[1])
        end = datetime.now()
        print(f"[Parallel Rider Matching] End:   {end.strftime('%H:%M:%S.%f')} | Elapsed: {(end - start).total_seconds():.3f}s")
        return best

    @staticmethod
    async def _submit_sub_order(restaurant_id: int) -> str:
        await asyncio.sleep(0.25)
        return f"Restaurant #{restaurant_id}: Confirmed"

    @staticmethod
    async def multi_restaurant_order_fanout(restaurant_ids: list[int]) -> list[str]:
        start = datetime.now()
        print(f"[Multi-Restaurant Fan-Out] Start: {start.strftime('%H:%M:%S.%f')}")
        confirmations = await asyncio.gather(*(ConcurrencyService._submit_sub_order(rid) for rid in restaurant_ids))
        end = datetime.now()
        print(f"[Multi-Restaurant Fan-Out] End:   {end.strftime('%H:%M:%S.%f')} | Elapsed: {(end - start).total_seconds():.3f}s")
        return list(confirmations)

    @staticmethod
    async def _calc_eta(order: Order) -> tuple[int, int]:
        await asyncio.sleep(0.15)
        return order.order_id, random.randint(10, 40)

    @staticmethod
    async def delivery_eta_recalculation(active_orders: list[Order]) -> dict[int, int]:
        start = datetime.now()
        print(f"[ETA Recalculation] Start: {start.strftime('%H:%M:%S.%f')}")
        results = await asyncio.gather(*(ConcurrencyService._calc_eta(o) for o in active_orders))
        end = datetime.now()
        print(f"[ETA Recalculation] End:   {end.strftime('%H:%M:%S.%f')} | Elapsed: {(end - start).total_seconds():.3f}s")
        return dict(results)

    @staticmethod
    async def dashboard_load(restaurant_id: int) -> dict:
        async def fetch_queue():
            await asyncio.sleep(0.2)
            return 6

        async def fetch_active_riders():
            await asyncio.sleep(0.2)
            return 4

        async def fetch_today_revenue():
            await asyncio.sleep(0.2)
            return 14850.50

        start = datetime.now()
        print(f"[Dashboard Load] Start: {start.strftime('%H:%M:%S.%f')}")
        queue, riders, revenue = await asyncio.gather(
            fetch_queue(), fetch_active_riders(), fetch_today_revenue()
        )
        end = datetime.now()
        print(f"[Dashboard Load] End:   {end.strftime('%H:%M:%S.%f')} | Elapsed: {(end - start).total_seconds():.3f}s")
        return {"restaurant_id": restaurant_id, "queue": queue, "active_riders": riders, "today_revenue": revenue}