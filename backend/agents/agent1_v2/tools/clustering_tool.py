import math
import random
from collections import defaultdict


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


class ClusteringTool:

    def run(self, orders, n_clusters=None):
        """
        Geographic K-Means clustering using latitude/longitude.
        """

        if not orders:
            return {}

        # -----------------------------
        # AUTO cluster selection
        # -----------------------------
        if n_clusters is None:
            n_clusters = max(
                1,
                min(
                    len(set(o.get("location", "") for o in orders)),  # zone diversity
                    len(orders)  # safety cap
                )
            )

        k = min(n_clusters, len(orders))

        # Better centroid initialization
        sampled = random.sample(orders, k)

        centroids = [
            (o["lat"], o["lon"])
            for o in sampled
        ]

        assignments = [0] * len(orders)

        MAX_ITERATIONS = 15

        for _ in range(MAX_ITERATIONS):

            changed = False

            # Assign orders to nearest centroid
            for i, order in enumerate(orders):

                nearest_cluster = min(
                    range(k),
                    key=lambda c: haversine_km(
                        centroids[c][0],
                        centroids[c][1],
                        order["lat"],
                        order["lon"]
                    )
                )

                if assignments[i] != nearest_cluster:
                    changed = True

                assignments[i] = nearest_cluster

            # Recompute centroids
            for c in range(k):

                members = [
                    orders[i]
                    for i, cluster_id in enumerate(assignments)
                    if cluster_id == c
                ]

                if not members:
                    continue

                centroids[c] = (
                    sum(o["lat"] for o in members) / len(members),
                    sum(o["lon"] for o in members) / len(members)
                )

            if not changed:
                break

        clusters = defaultdict(list)

        for idx, order in enumerate(orders):
            clusters[f"cluster_{assignments[idx]}"].append(order)

        return dict(clusters)