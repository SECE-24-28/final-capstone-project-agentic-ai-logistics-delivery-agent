import json
import os
from pathlib import Path
from collections import defaultdict


class AgentMemory:
    """
    Autonomous memory system for routing agent.

    Stores:
    - driver performance history
    - route distances
    - strategy effectiveness
    """

    def __init__(self, path=None):

        if path is None:
            path = os.path.join(
                os.path.dirname(__file__),
                "memory.json"
            )

        self.path = Path(os.path.abspath(path))

        if not self.path.exists():
            self._write({})

    # -----------------------------
    # Safe file writer
    # -----------------------------
    def _write(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    # -----------------------------
    # Safe loader
    # -----------------------------
    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    # -----------------------------
    # Memory → Planner Context
    # -----------------------------
    def get_context(self):
        """
        Returns structured memory signal for planner:
        - avg_distance_km
        - reliability score
        - best strategy per driver
        """

        data = self.load()
        context = {}

        for driver_id, stats in data.items():

            distances = stats.get("distances", [])
            strategies = stats.get("strategies", [])

            avg_distance = (
                sum(distances) / len(distances)
                if distances else None
            )

            # Best strategy = lowest distance outcome
            best_strategy = None
            if strategies:
                valid = [
                    s for s in strategies
                    if isinstance(s, dict) and "distance_km" in s
                ]

                if valid:
                    best_strategy = min(
                        valid,
                        key=lambda s: s["distance_km"]
                    ).get("plan")

            context[driver_id] = {
                "avg_distance_km": round(avg_distance, 2) if avg_distance else None,
                "runs": len(distances),
                "best_strategy": best_strategy
            }

        return context

    # -----------------------------
    # Update driver performance
    # -----------------------------
    def update_driver_stats(self, driver_id, distance_km, plan=None):

        data = self.load()

        if driver_id not in data:
            data[driver_id] = {
                "distances": [],
                "strategies": []
            }

        driver = data[driver_id]

        # Ensure schema consistency
        driver.setdefault("distances", [])
        driver.setdefault("strategies", [])

        # Store distance
        driver["distances"].append(round(float(distance_km), 2))
        driver["distances"] = driver["distances"][-20:]  # keep last 20

        # Store strategy outcome
        if plan:
            driver["strategies"].append({
                "plan": plan,
                "distance_km": round(float(distance_km), 2)
            })

            driver["strategies"] = driver["strategies"][-10:]  # keep last 10

        self._write(data)

    # -----------------------------
    # Driver ranking (NEW)
    # -----------------------------
    def get_driver_rankings(self):

        data = self.load()

        rankings = []

        for driver_id, stats in data.items():

            distances = stats.get("distances", [])

            if not distances:
                continue

            avg_distance = sum(distances) / len(distances)

            reliability = 1 / (1 + avg_distance)  # simple scoring

            rankings.append({
                "driver_id": driver_id,
                "avg_distance": round(avg_distance, 2),
                "reliability": round(reliability, 4),
                "trips": len(distances)
            })

        return sorted(rankings, key=lambda x: x["reliability"], reverse=True)

    # -----------------------------
    # Cleanup corrupted entries
    # -----------------------------
    def cleanup(self):

        data = self.load()
        cleaned = {}

        for driver_id, stats in data.items():

            if not isinstance(stats, dict):
                continue

            cleaned[driver_id] = {
                "distances": [
                    d for d in stats.get("distances", [])
                    if isinstance(d, (int, float))
                ],
                "strategies": [
                    s for s in stats.get("strategies", [])
                    if isinstance(s, dict)
                ]
            }

        self._write(cleaned)