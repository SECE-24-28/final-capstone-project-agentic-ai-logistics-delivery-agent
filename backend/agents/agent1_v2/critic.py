from statistics import mean, pstdev


class Critic:

    MIN_RATING = 4.0
    MIN_ON_TIME_RATE = 0.80

    def review(self, result, state):

        issues = []
        recommendations = []

        routes = result.get("routes") or {}
        distances = result.get("route_distances") or {}

        driver_map = {
            d.get("driver_id"): d
            for d in (state.drivers or [])
            if d.get("driver_id")
        }

        # -------------------------------------
        # Basic Validation
        # -------------------------------------

        total_orders = len(state.orders or [])
        total_drivers = len(state.drivers or [])

        active_drivers = [
            d for d, r in routes.items()
            if r and len(r) > 0
        ]

        if not active_drivers:
            issues.append("[CRITICAL] No orders assigned to any driver")

        # -------------------------------------
        # Dynamic Load Balancing
        # -------------------------------------

        loads = [
            len(routes.get(d.get("driver_id", ""), []))
            for d in (state.drivers or [])
        ]

        active_loads = [x for x in loads if x > 0]

        if len(active_loads) > 1:

            avg_load = mean(active_loads)
            load_std = pstdev(active_loads) if len(active_loads) > 1 else 0

            for driver_id, route in routes.items():

                if not route:
                    continue

                count = len(route)

                if count > avg_load + (2 * load_std):

                    issues.append(
                        f"[OVERLOAD] {driver_id} has "
                        f"{count} orders (avg={avg_load:.1f})"
                    )

                    recommendations.append({
                        "action": "redistribute_orders",
                        "driver": driver_id
                    })

        # -------------------------------------
        # Capacity Validation
        # -------------------------------------

        for driver_id, route in routes.items():

            driver = driver_map.get(driver_id)
            if not driver:
                continue

            total_weight = sum(
                o.get("weight_kg", 0) for o in route or []
            )

            capacity = driver.get("capacity", 0)

            if total_weight > capacity:

                issues.append(
                    f"[CAPACITY] {driver_id} "
                    f"{total_weight:.1f}kg > {capacity:.1f}kg"
                )

                recommendations.append({
                    "action": "move_orders",
                    "driver": driver_id,
                    "capacity": capacity,
                    "current_weight": round(total_weight, 2)
                })

        # -------------------------------------
        # Driver Reliability
        # -------------------------------------

        for driver in (state.drivers or []):

            driver_id = driver.get("driver_id")
            if not driver_id:
                continue

            assigned = len(routes.get(driver_id, []))

            if assigned == 0:
                continue

            rating = float(driver.get("rating", 0) or 0)
            on_time = float(driver.get("on_time_rate", 0) or 0)

            if rating < self.MIN_RATING:
                issues.append(f"[LOW_RATING] {driver_id} rating={rating}")

            if on_time < self.MIN_ON_TIME_RATE:
                issues.append(f"[LOW_ONTIME] {driver_id} on_time_rate={on_time}")

        # -------------------------------------
        # Experience Risk
        # -------------------------------------

        avg_orders = (
            total_orders / total_drivers
            if total_drivers else 0
        )

        for driver in (state.drivers or []):

            driver_id = driver.get("driver_id")
            if not driver_id:
                continue

            assigned = len(routes.get(driver_id, []))
            experience = driver.get("experience_years", 0)

            if (
                experience < 3
                and assigned > avg_orders * 1.3
            ):
                issues.append(
                    f"[EXPERIENCE_RISK] {driver_id} "
                    f"({experience} yrs) handling {assigned} orders"
                )

        # -------------------------------------
        # High Priority Assignment Quality
        # -------------------------------------

        for driver_id, route in routes.items():

            driver = driver_map.get(driver_id)
            if not driver:
                continue

            for order in route or []:

                if order.get("priority") != "HIGH":
                    continue

                if (
                    driver.get("rating", 0) < 4.2
                    or driver.get("on_time_rate", 0) < 0.85
                ):
                    issues.append(
                        f"[PRIORITY_RISK] "
                        f"{order.get('order_id', 'UNKNOWN')} "
                        f"assigned to {driver_id}"
                    )

        # -------------------------------------
        # Distance Analysis
        # -------------------------------------

        active_distances = [
            d for d in distances.values()
            if isinstance(d, (int, float)) and d > 0
        ]

        if len(active_distances) > 1:

            avg_distance = mean(active_distances)

            for driver_id, dist in distances.items():

                if not isinstance(dist, (int, float)):
                    continue

                if dist > avg_distance * 2.5:

                    issues.append(
                        f"[LONG_ROUTE] {driver_id} {dist:.2f} km"
                    )

        # -------------------------------------
        # Summary
        # -------------------------------------

        return {
            "approved": len(issues) == 0,
            "issues": issues,
            "recommendations": recommendations,
            "summary": {
                "total_orders": total_orders,
                "total_drivers": total_drivers,
                "active_drivers": len(active_drivers),
                "average_orders_per_driver": (
                    round(total_orders / total_drivers, 2)
                    if total_drivers else 0
                )
            }
        }