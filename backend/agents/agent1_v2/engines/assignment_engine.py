import math
from datetime import datetime, timedelta

PRIORITY_RANK = {
    "HIGH": 0,
    "NORMAL": 1,
    "LOW": 2
}

SHIFT_START = "08:30"
AVG_SPEED_KMH = 30


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    return R * 2 * math.asin(math.sqrt(a))


def _parse_time(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%H:%M")
    except Exception:
        return None


class AssignmentEngine:

    def __init__(self):
        pass

    # --------------------------------------------------
    # Dynamic radius
    # --------------------------------------------------
    def _dynamic_radius(self, drivers, orders):

        points = []

        for d in drivers:
            points.append((d["lat"], d["lon"]))

        for o in orders:
            points.append((o["lat"], o["lon"]))

        if len(points) < 2:
            return 8.0

        max_dist = 0
        sample_size = min(len(points), 50)

        for i in range(sample_size):
            for j in range(i + 1, sample_size):
                dist = haversine_km(
                    points[i][0], points[i][1],
                    points[j][0], points[j][1]
                )
                max_dist = max(max_dist, dist)

        return max(8.0, max_dist * 0.20)

    # --------------------------------------------------
    # Arrival estimation
    # --------------------------------------------------
    def _estimate_arrival(self, driver, assigned_orders, candidate_order):

        cur_lat = driver["lat"]
        cur_lon = driver["lon"]

        distance = 0.0

        for order in list(assigned_orders) + [candidate_order]:

            distance += haversine_km(
                cur_lat, cur_lon,
                order["lat"], order["lon"]
            )

            cur_lat = order["lat"]
            cur_lon = order["lon"]

        travel_minutes = (distance / AVG_SPEED_KMH) * 60

        return datetime.strptime(SHIFT_START, "%H:%M") + timedelta(minutes=travel_minutes)

    # --------------------------------------------------
    # Time feasibility
    # --------------------------------------------------
    def _time_feasible(self, driver, assigned_orders, order):

        end_time = _parse_time(order.get("time_window_end"))
        if not end_time:
            return True, None

        arrival = self._estimate_arrival(driver, assigned_orders, order)
        return arrival <= end_time, arrival

    # --------------------------------------------------
    # Weight feasibility
    # --------------------------------------------------
    def _weight_feasible(self, driver, assigned_orders, order):

        max_weight = driver.get("max_weight_kg", float("inf"))

        current_weight = sum(
            o.get("weight_kg", 0) for o in assigned_orders
        )

        return current_weight + order.get("weight_kg", 0) <= max_weight

    # --------------------------------------------------
    # Candidate generation
    # --------------------------------------------------
    def _candidate_drivers(
        self,
        drivers,
        assignments,
        loads,
        capacities,
        order,
        radius
    ):

        candidates = []
        rejected = []

        for driver in drivers:

            driver_id = driver["driver_id"]

            # NOTE: removed incorrect capacity blocking (FIXED)

            if not self._weight_feasible(
                driver,
                assignments[driver_id],
                order
            ):
                continue

            feasible, arrival = self._time_feasible(
                driver,
                assignments[driver_id],
                order
            )

            if not feasible:
                rejected.append({
                    "driver_id": driver_id,
                    "reason": "time_window",
                    "arrival": arrival.strftime("%H:%M") if arrival else None
                })
                continue

            distance = haversine_km(
                driver["lat"], driver["lon"],
                order["lat"], order["lon"]
            )

            same_zone = (
                driver.get("zone")
                and order.get("zone")
                and driver["zone"] == order["zone"]
            )

            candidates.append({
                "driver_id": driver_id,
                "distance_km": distance,
                "same_zone": same_zone,
                "local": distance <= radius,
                "load": loads[driver_id]
            })

        return candidates, rejected

    # --------------------------------------------------
    # Driver selection (FIXED)
    # --------------------------------------------------
    def _select_driver(self, candidates, strategy):

        if not candidates:
            return None

        zone_pool = [c for c in candidates if c["same_zone"]]
        pool = zone_pool or candidates

        if strategy == "nearest_zone":

            return min(
                pool,
                key=lambda x: (
                    x["distance_km"],
                    x["load"]
                )
            )["driver_id"]

        elif strategy == "balanced":

            return min(
                pool,
                key=lambda x: (
                    x["load"],
                    x["distance_km"]
                )
            )["driver_id"]

        else:

            return min(
                pool,
                key=lambda x: (
                    x["distance_km"],
                    x["load"]
                )
            )["driver_id"]

    # --------------------------------------------------
    # Main assignment
    # --------------------------------------------------
    def assign_orders(self, drivers, orders, strategy="nearest_zone"):

        assignments = {d["driver_id"]: [] for d in drivers}
        unassigned_orders = []

        loads = {
            d["driver_id"]: d.get("current_load", 0)
            for d in drivers
        }

        capacities = {
            d["driver_id"]: d.get("capacity", 999)
            for d in drivers
        }

        radius = self._dynamic_radius(drivers, orders)

        print(f"  [Assignment] Dynamic Radius = {radius:.2f} km")

        if strategy == "priority_first":
            sorted_orders = sorted(
                orders,
                key=lambda o: (
                    PRIORITY_RANK.get(o.get("priority", "NORMAL"), 99),
                    o.get("time_window_end") or "99:99"
                )
            )
        else:
            sorted_orders = sorted(
                orders,
                key=lambda o: (
                    o.get("zone", ""),
                    PRIORITY_RANK.get(o.get("priority", "NORMAL"), 99)
                )
            )

        for order in sorted_orders:

            candidates, rejected = self._candidate_drivers(
                drivers,
                assignments,
                loads,
                capacities,
                order,
                radius
            )

            if not candidates:
                unassigned_orders.append(order)
                continue

            selected_driver = self._select_driver(candidates, strategy)

            if not selected_driver:
                unassigned_orders.append(order)
                continue

            assignments[selected_driver].append(order)
            loads[selected_driver] += 1

        return {
            "assignments": assignments,
            "unassigned_orders": unassigned_orders
        }