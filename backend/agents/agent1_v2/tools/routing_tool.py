from typing import Dict, List


class RoutingTool:

    VALID_STRATEGIES = {
        "nearest_neighbor",
        "priority_first",
        "shortest_distance"  # alias safety
    }

    def __init__(self, route_optimizer):
        self.route_optimizer = route_optimizer

    def run(
        self,
        driver: Dict,
        assigned_orders: List[Dict],
        strategy: str = "nearest_neighbor"
    ) -> List[Dict]:

        # -----------------------------
        # Strategy normalization (FIX)
        # -----------------------------
        if strategy == "shortest_distance":
            strategy = "nearest_neighbor"

        if strategy not in self.VALID_STRATEGIES:
            strategy = "nearest_neighbor"

        if not assigned_orders:
            return []

        return self.route_optimizer.optimize_route(
            driver,
            assigned_orders,
            strategy
        )

    def calculate_distance(
        self,
        driver: Dict,
        route: List[Dict]
    ):

        if not route:
            return 0.0

        return self.route_optimizer.calculate_route_distance(
            driver,
            route
        )