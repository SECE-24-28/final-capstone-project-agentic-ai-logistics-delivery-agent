import math
import requests

PRIORITY_RANK = {"HIGH": 0, "NORMAL": 1, "LOW": 2}

# OSRM Public API
OSRM_BASE = "http://router.project-osrm.org"

# Prevent huge matrix requests
MAX_MATRIX_POINTS = 50

# Caches
_route_cache = {}
_matrix_cache = {}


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


def _osrm_route(coords):
    """
    coords = [(lat,lon), (lat,lon), ...]

    Returns:
        (distance_km, duration_min, geometry)
    """

    cache_key = tuple(coords)

    if cache_key in _route_cache:
        return _route_cache[cache_key]

    coord_str = ";".join(
        f"{lon},{lat}"
        for lat, lon in coords
    )

    url = f"{OSRM_BASE}/route/v1/driving/{coord_str}"

    params = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "false"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        data = response.json()

        if data.get("code") == "Ok":

            route = data["routes"][0]

            result = (
                round(route["distance"] / 1000, 3),
                round(route["duration"] / 60, 1),
                route["geometry"]["coordinates"]
            )

            _route_cache[cache_key] = result

            return result

    except Exception as e:
        print(f"  [OSRM] Route error: {e}")

    return None


def _osrm_distance(lat1, lon1, lat2, lon2):

    result = _osrm_route([
        (lat1, lon1),
        (lat2, lon2)
    ])

    if result:
        return result[0]

    return haversine_km(
        lat1,
        lon1,
        lat2,
        lon2
    )


def _build_osrm_matrix(points):
    """
    points = [(lat,lon), ...]

    Returns NxN distance matrix in KM
    """

    if len(points) > MAX_MATRIX_POINTS:
        return None

    cache_key = tuple(points)

    if cache_key in _matrix_cache:
        return _matrix_cache[cache_key]

    coord_str = ";".join(
        f"{lon},{lat}"
        for lat, lon in points
    )

    url = f"{OSRM_BASE}/table/v1/driving/{coord_str}"

    try:
        response = requests.get(
            url,
            params={"annotations": "distance"},
            timeout=20
        )

        data = response.json()

        if data.get("code") == "Ok":

            matrix = [
                [d / 1000 for d in row]
                for row in data["distances"]
            ]

            _matrix_cache[cache_key] = matrix

            return matrix

    except Exception as e:
        print(f"  [OSRM] Matrix error: {e}")

    return None


class RouteOptimizer:

    def optimize_route(
        self,
        driver,
        orders,
        strategy="nearest_neighbor"
    ):

        if not orders:
            return []

        start = (
            driver.get("lat", 0),
            driver.get("lon", 0)
        )

        if strategy == "priority_first":

            high_priority = [
                o for o in orders
                if o.get("priority") == "HIGH"
            ]

            others = [
                o for o in orders
                if o.get("priority") != "HIGH"
            ]

            route_high, last_pos = self._nn_driving(
                start,
                high_priority
            )

            route_other, _ = self._nn_driving(
                last_pos,
                others
            )

            return route_high + route_other

        route, _ = self._nn_driving(
            start,
            orders
        )

        return route

    def _nn_driving(self, start, orders):

        if not orders:
            return [], start

        points = (
            [start]
            + [
                (o["lat"], o["lon"])
                for o in orders
            ]
        )

        if len(points) > MAX_MATRIX_POINTS:
            print(
                f"  [OSRM] Too many points ({len(points)}), "
                "using haversine fallback"
            )
            return self._nn_haversine(
                start,
                orders
            )

        matrix = _build_osrm_matrix(points)

        if matrix:
            return self._nn_from_matrix(
                start,
                orders,
                matrix
            )

        print("  [OSRM] Falling back to Haversine")

        return self._nn_haversine(
            start,
            orders
        )

    def _nn_from_matrix(
        self,
        start,
        orders,
        matrix
    ):

        remaining = list(range(len(orders)))

        route = []

        current_idx = 0

        while remaining:

            nearest_idx = min(
                remaining,
                key=lambda i: matrix[current_idx][i + 1]
            )

            route.append(
                orders[nearest_idx]
            )

            current_idx = nearest_idx + 1

            remaining.remove(nearest_idx)

        last_order = route[-1]

        return route, (
            last_order["lat"],
            last_order["lon"]
        )

    def _nn_haversine(
        self,
        start,
        orders
    ):

        remaining = list(orders)

        route = []

        current = start

        while remaining:

            nearest = min(
                remaining,
                key=lambda o: haversine_km(
                    current[0],
                    current[1],
                    o["lat"],
                    o["lon"]
                )
            )

            route.append(nearest)

            current = (
                nearest["lat"],
                nearest["lon"]
            )

            remaining.remove(nearest)

        return route, current

    def calculate_route_distance(
        self,
        driver,
        route
    ):

        if not route:
            return 0.0

        points = (
            [
                (
                    driver.get("lat", 0),
                    driver.get("lon", 0)
                )
            ]
            + [
                (o["lat"], o["lon"])
                for o in route
            ]
        )

        result = _osrm_route(points)

        if result:

            distance_km, duration_min, geometry = result

            for order in route:
                order["_osrm_geometry"] = geometry

            print(
                f"  [OSRM] Distance={distance_km} km "
                f"| Duration={duration_min} min"
            )

            return distance_km

        return round(
            sum(
                haversine_km(
                    points[i][0],
                    points[i][1],
                    points[i + 1][0],
                    points[i + 1][1]
                )
                for i in range(len(points) - 1)
            ),
            3
        )

    def get_route_geometry(
        self,
        driver,
        route
    ):

        if not route:
            return []

        points = (
            [
                (
                    driver.get("lat", 0),
                    driver.get("lon", 0)
                )
            ]
            + [
                (o["lat"], o["lon"])
                for o in route
            ]
        )

        result = _osrm_route(points)

        if result:
            return result[2]

        return []