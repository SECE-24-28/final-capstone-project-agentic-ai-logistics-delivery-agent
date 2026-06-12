import math
from copy import deepcopy
from datetime import datetime, timedelta

SHIFT_START = "08:30"
AVG_SPEED_KMH = 25

TABU_TTL = 3

MAX_REBALANCE_MOVES = 10
MAX_REBALANCE_RADIUS_KM = 15.0


def _parse_time(value):
    if not value:
        return None
    return datetime.strptime(value, "%H:%M")


def _haversine_km(lat1, lon1, lat2, lon2):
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


def _driver_order_distance(driver, order):
    return _haversine_km(
        driver["lat"],
        driver["lon"],
        order["lat"],
        order["lon"]
    )


def _estimate_route(driver, orders):

    if not orders:
        return []

    remaining = orders[:]

    current_lat = driver["lat"]
    current_lon = driver["lon"]

    route = []

    while remaining:

        nearest = min(
            remaining,
            key=lambda o:
            _haversine_km(
                current_lat,
                current_lon,
                o["lat"],
                o["lon"]
            )
        )

        route.append(nearest)

        current_lat = nearest["lat"]
        current_lon = nearest["lon"]

        remaining.remove(nearest)

    return route


def _route_distance(driver, orders):

    route = _estimate_route(driver, orders)

    if not route:
        return 0

    total = 0

    curr_lat = driver["lat"]
    curr_lon = driver["lon"]

    for order in route:

        total += _haversine_km(
            curr_lat,
            curr_lon,
            order["lat"],
            order["lon"]
        )

        curr_lat = order["lat"]
        curr_lon = order["lon"]

    return total


def _time_window_penalty(driver, orders):

    route = _estimate_route(driver, orders)

    shift_start = _parse_time(SHIFT_START)

    elapsed_km = 0

    curr_lat = driver["lat"]
    curr_lon = driver["lon"]

    penalty = 0

    for order in route:

        leg = _haversine_km(
            curr_lat,
            curr_lon,
            order["lat"],
            order["lon"]
        )

        elapsed_km += leg

        arrival = shift_start + timedelta(
            minutes=(elapsed_km / AVG_SPEED_KMH) * 60
        )

        if order.get("priority") == "HIGH":

            end = _parse_time(
                order.get("time_window_end")
            )

            if end and arrival > end:

                penalty += (
                    arrival - end
                ).total_seconds() / 60

        curr_lat = order["lat"]
        curr_lon = order["lon"]

    return penalty


class RebalanceTool:

    def __init__(self):

        self.move_history = []
        self.run_count = 0

    def _cleanup_history(self):

        self.move_history = [
            m
            for m in self.move_history
            if m["expires"] >= self.run_count
        ]

    def _is_tabu(
        self,
        order_id,
        from_driver,
        to_driver
    ):

        for move in self.move_history:

            if (
                move["order_id"] == order_id
                and (
                    (
                        move["from"] == from_driver
                        and move["to"] == to_driver
                    )
                    or
                    (
                        move["from"] == to_driver
                        and move["to"] == from_driver
                    )
                )
            ):
                return True

        return False

    def _remember(
        self,
        order_id,
        from_driver,
        to_driver
    ):

        self.move_history.append(
            {
                "order_id": order_id,
                "from": from_driver,
                "to": to_driver,
                "expires":
                    self.run_count + TABU_TTL
            }
        )

    def _distance_summary(
        self,
        assignments,
        driver_map
    ):

        return {
            d: _route_distance(
                driver_map[d],
                orders
            )
            for d, orders in assignments.items()
        }

    def _distance_spread(
        self,
        assignments,
        driver_map
    ):

        distances = self._distance_summary(
            assignments,
            driver_map
        )

        if len(distances) < 2:
            return 0

        vals = list(distances.values())

        return max(vals) - min(vals)

    def _objective(
        self,
        assignments,
        driver_map
    ):

        distances = self._distance_summary(
            assignments,
            driver_map
        )

        total_distance = sum(
            distances.values()
        )

        spread = (
            max(distances.values())
            - min(distances.values())
            if len(distances) > 1
            else 0
        )

        lateness = 0

        for driver_id, orders in assignments.items():

            lateness += _time_window_penalty(
                driver_map[driver_id],
                orders
            )

        return (
            total_distance
            + spread * 5
            + lateness * 20
        )

    def _candidate_moves(
        self,
        assignments,
        driver_map
    ):

        distances = self._distance_summary(
            assignments,
            driver_map
        )

        if not distances:
            return []

        heaviest_driver = max(
            distances,
            key=distances.get
        )

        candidates = []

        for order in assignments.get(
            heaviest_driver,
            []
        ):

            for target_driver in driver_map:

                if target_driver == heaviest_driver:
                    continue

                if self._is_tabu(
                    order["order_id"],
                    heaviest_driver,
                    target_driver
                ):
                    continue

                target = driver_map[target_driver]

                dist = _driver_order_distance(
                    target,
                    order
                )

                if dist > MAX_REBALANCE_RADIUS_KM:
                    continue

                capacity = target.get(
                    "capacity",
                    999
                )

                if (
                    len(
                        assignments.get(
                            target_driver,
                            []
                        )
                    )
                    >= capacity
                ):
                    continue

                candidates.append(
                    (
                        heaviest_driver,
                        target_driver,
                        order
                    )
                )

        return candidates

    def run(
        self,
        assignments,
        route_distances,
        drivers,
        threshold_km=10.0,
        routing_strategy="nearest_neighbor"
    ):

        self.run_count += 1

        self._cleanup_history()

        assignments = deepcopy(assignments)

        driver_map = {
            d["driver_id"]: d
            for d in drivers
        }

        for _ in range(
            MAX_REBALANCE_MOVES
        ):

            spread = self._distance_spread(
                assignments,
                driver_map
            )

            if spread <= threshold_km:
                break

            current_score = self._objective(
                assignments,
                driver_map
            )

            best_score = current_score
            best_move = None

            for (
                from_driver,
                to_driver,
                order
            ) in self._candidate_moves(
                assignments,
                driver_map
            ):

                temp = deepcopy(
                    assignments
                )

                temp[from_driver].remove(
                    order
                )

                temp[to_driver].append(
                    order
                )

                score = self._objective(
                    temp,
                    driver_map
                )

                if score < best_score:

                    best_score = score

                    best_move = (
                        from_driver,
                        to_driver,
                        order
                    )

            if not best_move:
                break

            from_driver, to_driver, order = best_move

            assignments[from_driver].remove(
                order
            )

            assignments[to_driver].append(
                order
            )

            self._remember(
                order["order_id"],
                from_driver,
                to_driver
            )

            print(
                f"[REBALANCE] "
                f"{order['order_id']} "
                f"{from_driver} -> {to_driver}"
            )

        return assignments