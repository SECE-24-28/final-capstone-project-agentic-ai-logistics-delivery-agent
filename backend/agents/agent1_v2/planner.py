import math
import json
import os
from collections import Counter

from groq import Groq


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


class Planner:

    def __init__(self):

        

        self.client = Groq(api_key=api_key)

    # =====================================================
    # DATASET ANALYSIS
    # =====================================================

    def _analyze_dataset(self, state):

        orders = state.orders
        drivers = state.drivers

        high_priority = sum(
            1
            for o in orders
            if o.get("priority") == "HIGH"
        )

        total_weight = sum(
            o.get("weight_kg", 0)
            for o in orders
        )

        total_capacity = sum(
            d.get("capacity", 0)
            for d in drivers
        )

        locations = Counter(
            o.get("location", "UNKNOWN")
            for o in orders
        )

        return {
            "total_orders": len(orders),
            "total_drivers": len(drivers),
            "high_priority": high_priority,
            "total_weight": round(total_weight, 2),
            "total_capacity": total_capacity,
            "zones": dict(locations)
        }

    # =====================================================
    # CRITIC FEEDBACK COLLECTION
    # =====================================================

    def _collect_critic_feedback(self, state):

        issue_counter = Counter()

        for review in state.feedback:

            for issue in review.get("issues", []):

                if issue.startswith("[TIME_WINDOW]"):
                    issue_counter["TIME_WINDOW"] += 1

                elif issue.startswith("[DIST_IMBALANCE]"):
                    issue_counter["DIST_IMBALANCE"] += 1

                elif issue.startswith("[LOAD]"):
                    issue_counter["LOAD"] += 1

                elif issue.startswith("[CAPACITY]"):
                    issue_counter["CAPACITY"] += 1

                elif issue.startswith("[WEIGHT]"):
                    issue_counter["WEIGHT"] += 1

                elif issue.startswith("[UNASSIGNED]"):
                    issue_counter["UNASSIGNED"] += 1

        return issue_counter

    # =====================================================
    # LLM PLANNING
    # =====================================================

    def _llm_plan(self, analysis, feedback):

        prompt = f"""
You are an expert logistics route planner.

DATASET ANALYSIS:
{json.dumps(analysis, indent=2)}

PREVIOUS ISSUES:
{json.dumps(dict(feedback), indent=2)}

Available assignment strategies:
- nearest_zone
- balanced
- priority_first

Available routing strategies:
- nearest_neighbor
- priority_first

Rules:
1. High priority deliveries should be prioritized.
2. Capacity violations should favor balanced assignment.
3. Distance imbalance should trigger rebalance.
4. Return ONLY valid JSON.

Expected format:

{{
  "assignment_strategy": "nearest_zone",
  "routing_strategy": "nearest_neighbor",
  "rebalance": false
}}
"""

        response = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content":
                    "You are a route planning AI. "
                    "Return JSON only."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_completion_tokens=200
        )

        content = response.choices[0].message.content

        try:
            return json.loads(content)

        except Exception:
            print("\nLLM returned invalid JSON:")
            print(content)

            return {
                "assignment_strategy": "balanced",
                "routing_strategy": "nearest_neighbor",
                "rebalance": False
            }

    # =====================================================
    # MAIN PLANNING METHOD
    # =====================================================

    def plan(self, state):

        analysis = self._analyze_dataset(state)

        feedback = self._collect_critic_feedback(state)

        try:

            decision = self._llm_plan(
                analysis,
                feedback
            )

        except Exception as e:

            print("\nPlanner LLM Error:", str(e))

            decision = {
                "assignment_strategy": "balanced",
                "routing_strategy": "nearest_neighbor",
                "rebalance": False
            }

        plan = {
            "objective": [
                "maximize_high_priority_success",
                "minimize_total_distance",
                "balance_driver_workload",
                "respect_driver_capacity",
                "minimize_late_deliveries"
            ],
            "assignment_strategy":
                decision.get(
                    "assignment_strategy",
                    "balanced"
                ),
            "routing_strategy":
                decision.get(
                    "routing_strategy",
                    "nearest_neighbor"
                ),
            "steps": [
                "cluster_orders",
                "assign_orders",
                "generate_routes",
                "validate_routes"
            ]
        }

        if decision.get("rebalance", False):
            plan["steps"].append("rebalance")

        print("\n=== LLM GENERATED PLAN ===")
        print(json.dumps(plan, indent=4))

        return plan