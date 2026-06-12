class Executor:

    def __init__(
        self,
        clustering_tool,
        assignment_tool,
        routing_tool,
        maps_tool=None,
        rebalance_tool=None
    ):
        self.clustering_tool = clustering_tool
        self.assignment_tool = assignment_tool
        self.routing_tool = routing_tool
        self.maps_tool = maps_tool
        self.rebalance_tool = rebalance_tool

    def execute(self, plan, state):

        print("\n========== EXECUTION ==========")

        clusters = {}

        # -----------------------------
        # Clustering
        # -----------------------------
        if "cluster_orders" in plan.get("steps", []):

            try:
                clusters = self.clustering_tool.run(state.orders or [])
                print(f"[CLUSTERING] Created {len(clusters)} clusters")

            except Exception as e:
                print(f"[CLUSTERING ERROR] {e}")

        # -----------------------------
        # Assignment
        # -----------------------------
        try:
            assignment_result = self.assignment_tool.run(
                state.drivers or [],
                state.orders or [],
                plan.get("assignment_strategy", "nearest_zone")
            )

        except Exception as e:
            raise RuntimeError(f"Assignment failed: {e}")

        assignments = assignment_result.get("assignments") or {}
        unassigned_orders = assignment_result.get("unassigned_orders") or []

        # -----------------------------
        # Routing
        # -----------------------------
        routes = {}
        route_distances = {}

        for driver in (state.drivers or []):

            driver_id = driver.get("driver_id")
            if not driver_id:
                continue

            assigned_orders = assignments.get(driver_id, [])

            try:
                route = self.routing_tool.run(
                    driver,
                    assigned_orders,
                    plan.get("routing_strategy", "nearest_neighbor")
                ) or []

                distance = self.routing_tool.calculate_distance(driver, route) or 0

                routes[driver_id] = route
                route_distances[driver_id] = round(distance, 3)

            except Exception as e:
                print(f"[ROUTING ERROR] {driver_id}: {e}")
                routes[driver_id] = []
                route_distances[driver_id] = 0

        # -----------------------------
        # Fleet Metrics
        # -----------------------------
        fleet_distance = round(sum(route_distances.values()), 2)

        total_orders = sum(len(r or []) for r in routes.values())
        active_drivers = sum(1 for r in routes.values() if r)

        # -----------------------------
        # Driver Utilization
        # -----------------------------
        driver_utilization = {}

        for driver in (state.drivers or []):

            driver_id = driver.get("driver_id")
            if not driver_id:
                continue

            capacity = max(driver.get("capacity", 1), 1)

            driver_utilization[driver_id] = round(
                len(assignments.get(driver_id, [])) / capacity,
                2
            )

        # -----------------------------
        # Maps
        # -----------------------------
        map_paths = {}
        fleet_map_path = ""

        if self.maps_tool:

            for driver in (state.drivers or []):

                driver_id = driver.get("driver_id")
                if not driver_id:
                    continue

                route = routes.get(driver_id, [])
                if not route:
                    continue

                try:
                    map_paths[driver_id] = self.maps_tool.build_driver_map(
                        driver,
                        route,
                        route_stats={
                            "distance_km": route_distances.get(driver_id, 0)
                        }
                    )
                except Exception as e:
                    print(f"[MAP ERROR] {driver_id}: {e}")

            try:
                fleet_map_path = self.maps_tool.build_fleet_map(
                    state.drivers or [],
                    routes,
                    route_distances
                )
            except Exception as e:
                print(f"[FLEET MAP ERROR] {e}")

        # -----------------------------
        # UPDATE STATE
        # -----------------------------
        state.assignments = assignments
        state.routes = routes
        state.route_distances = route_distances
        state.map_paths = map_paths
        state.fleet_map_path = fleet_map_path

        # -----------------------------
        # CRITICAL FIX: RETURN SHAPE GUARANTEE
        # (RouteAgent depends on these keys)
        # -----------------------------
        return {
            "assignments": assignments,
            "unassigned_orders": unassigned_orders,
            "routes": routes,
            "route_distances": route_distances,
            "fleet_distance_km": fleet_distance,
            "active_drivers": active_drivers,
            "total_orders": total_orders,
            "driver_utilization": driver_utilization,
            "overloads": [],
            "quality_score": 0,
            "map_paths": map_paths,
            "fleet_map_path": fleet_map_path
        }