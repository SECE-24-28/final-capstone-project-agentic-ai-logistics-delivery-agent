from math import radians, sin, cos, asin, sqrt


MAX_ASSIGNMENT_DISTANCE_KM = 25.0


def _haversine_km(lat1, lon1, lat2, lon2):
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    return 6371.0 * 2 * asin(sqrt(a))


class ValidationTool:

    def __init__(
        self,
        max_assignment_distance_km=MAX_ASSIGNMENT_DISTANCE_KM
    ):
        self.max_assignment_distance_km = max_assignment_distance_km

    def run(
        self,
        assignments,
        drivers,
        orders=None
    ):

        issues = []
        recommendations = []

        assigned_orders = set()

        driver_map = {
            d["driver_id"]: d
            for d in drivers
        }

        valid_order_ids = (
            {o["order_id"] for o in orders}
            if orders
            else set()
        )

        # -------------------------------------------------
        # DRIVER LEVEL VALIDATION
        # -------------------------------------------------

        for driver_id, order_list in assignments.items():

            driver = driver_map.get(driver_id)

            if not driver:

                issues.append(
                    f"[INVALID_DRIVER] Unknown driver {driver_id}"
                )

                recommendations.append({
                    "action":
                        "remove_invalid_driver_assignment",
                    "issue":
                        "INVALID_DRIVER",
                    "driver_id":
                        driver_id
                })

                continue

            if order_list is None:

                issues.append(
                    f"[INVALID_OWNERSHIP] {driver_id} "
                    f"has null assignment list"
                )

                recommendations.append({
                    "action":
                        "repair_driver_assignment_list",
                    "issue":
                        "INVALID_OWNERSHIP",
                    "driver_id":
                        driver_id
                })

                continue

            # -----------------------------------------
            # CAPACITY CHECK
            # -----------------------------------------

            current_load = driver.get(
                "current_load",
                0
            )

            assigned_count = len(order_list)

            max_capacity = driver.get(
                "capacity",
                999
            )

            if current_load + assigned_count > max_capacity:

                issues.append(
                    f"[CAPACITY] {driver_id} exceeds "
                    f"capacity "
                    f"({current_load + assigned_count}"
                    f">{max_capacity})"
                )

                recommendations.append({
                    "action":
                        "reduce_driver_load",
                    "issue":
                        "CAPACITY",
                    "driver_id":
                        driver_id
                })

            # -----------------------------------------
            # WEIGHT CHECK
            # -----------------------------------------

            max_weight = driver.get(
                "max_weight_kg"
            )

            if max_weight:

                total_weight = sum(
                    o.get("weight_kg", 0)
                    for o in order_list
                )

                if total_weight > max_weight:

                    issues.append(
                        f"[WEIGHT] {driver_id} exceeds "
                        f"weight limit "
                        f"({total_weight:.1f}"
                        f">{max_weight}kg)"
                    )

                    recommendations.append({
                        "action":
                            "move_heavy_order",
                        "issue":
                            "WEIGHT",
                        "driver_id":
                            driver_id
                    })

            # -----------------------------------------
            # DUPLICATES INSIDE SAME DRIVER
            # -----------------------------------------

            local_seen = set()

            for order in order_list:

                if not order:

                    issues.append(
                        f"[INVALID_ORDER] "
                        f"{driver_id} contains null order"
                    )

                    continue

                order_id = order.get("order_id")

                if not order_id:

                    issues.append(
                        f"[INVALID_ORDER] "
                        f"{driver_id} contains malformed order"
                    )

                    continue

                if order_id in local_seen:

                    issues.append(
                        f"[DUPLICATE_LOCAL] "
                        f"{driver_id} contains "
                        f"{order_id} multiple times"
                    )

                local_seen.add(order_id)

                # ---------------------------------
                # GLOBAL DUPLICATE
                # ---------------------------------

                if order_id in assigned_orders:

                    issues.append(
                        f"[DUPLICATE] "
                        f"Order {order_id} "
                        f"assigned multiple times"
                    )

                    recommendations.append({
                        "action":
                            "deduplicate_order_assignment",
                        "issue":
                            "DUPLICATE",
                        "order_id":
                            order_id
                    })

                assigned_orders.add(order_id)

                # ---------------------------------
                # COORDINATE VALIDATION
                # ---------------------------------

                lat = order.get("lat")
                lon = order.get("lon")

                if (
                    lat is None
                    or lon is None
                    or lat < -90
                    or lat > 90
                    or lon < -180
                    or lon > 180
                ):

                    issues.append(
                        f"[INVALID_COORDINATES] "
                        f"{order_id}"
                    )

                # ---------------------------------
                # GEOGRAPHIC FEASIBILITY
                # ---------------------------------

                distance = _haversine_km(
                    driver["lat"],
                    driver["lon"],
                    lat,
                    lon
                )

                if distance > self.max_assignment_distance_km:

                    issues.append(
                        f"[GEO_MISMATCH] "
                        f"{order_id} assigned to "
                        f"{driver_id} "
                        f"({distance:.1f}km away)"
                    )

                    recommendations.append({
                        "action":
                            "assign_nearer_driver",
                        "issue":
                            "GEO_MISMATCH",
                        "order_id":
                            order_id,
                        "driver_id":
                            driver_id
                    })

        # -------------------------------------------------
        # GLOBAL ORDER VALIDATION
        # -------------------------------------------------

        if orders:

            missing = (
                valid_order_ids
                - assigned_orders
            )

            for order_id in sorted(missing):

                issues.append(
                    f"[UNASSIGNED] {order_id}"
                )

                recommendations.append({
                    "action":
                        "assign_to_driver",
                    "issue":
                        "UNASSIGNED",
                    "order_id":
                        order_id
                })

            unknown = (
                assigned_orders
                - valid_order_ids
            )

            for order_id in sorted(unknown):

                issues.append(
                    f"[ORPHAN] {order_id}"
                )

                recommendations.append({
                    "action":
                        "remove_unknown_assignment",
                    "issue":
                        "ORPHAN",
                    "order_id":
                        order_id
                })

        # -------------------------------------------------
        # EMPTY FLEET CHECK
        # -------------------------------------------------

        active_drivers = sum(
            1
            for orders_list in assignments.values()
            if orders_list
        )

        if active_drivers == 0:

            issues.append(
                "[EMPTY_ASSIGNMENT] No driver "
                "received any order"
            )

            recommendations.append({
                "action":
                    "rerun_assignment_engine",
                "issue":
                    "EMPTY_ASSIGNMENT"
            })

        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "recommendations": recommendations
        }