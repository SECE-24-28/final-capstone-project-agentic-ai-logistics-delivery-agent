import json
import os
import traceback

from agents.agent1_v2.state import AgentState


class RouteAgent:

    MAX_ITERATIONS = 10

    FALLBACK_CYCLE = [
        {
            "assignment_strategy": "nearest_zone",
            "routing_strategy": "nearest_neighbor"
        },
        {
            "assignment_strategy": "priority_first",
            "routing_strategy": "priority_first"
        },
        {
            "assignment_strategy": "balanced",
            "routing_strategy": "nearest_neighbor"
        },
        {
            "assignment_strategy": "balanced",
            "routing_strategy": "priority_first"
        }
    ]

    def __init__(
        self,
        planner,
        executor,
        critic,
        memory,
        validation_tool
    ):
        self.planner = planner
        self.executor = executor
        self.critic = critic
        self.memory = memory
        self.validation_tool = validation_tool

        self._output_path = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "../../output/routes.json"
            )
        )

    # ============================================================
    # Main Agent Loop
    # ============================================================

    def run(self, drivers, orders):

        state = AgentState(
            drivers=drivers,
            orders=orders
        )

        state.memory_context = self.memory.get_context()

        print("\n===================================================")
        print(" AUTONOMOUS ROUTE PLANNING AGENT")
        print("===================================================")

        print(
            f"Drivers={len(drivers)} "
            f"Orders={len(orders)}"
        )

        best_result = None
        best_plan = None
        best_score = float("-inf")

        stale_count = 0
        last_issue_signature = None

        fallback_idx = 0
        seen_plans = []

        for iteration in range(self.MAX_ITERATIONS):

            print("\n" + "=" * 60)
            print(f"ITERATION {iteration + 1}/{self.MAX_ITERATIONS}")
            print("=" * 60)

            state.iteration = iteration

            try:

                # ====================================================
                # PLAN
                # ====================================================

                plan = self.planner.plan(state)

                plan_key = (
                    f"{plan['assignment_strategy']}_"
                    f"{plan['routing_strategy']}"
                )

                repeat_count = seen_plans.count(plan_key)

                if repeat_count >= 2:

                    print(
                        "\n[Agent] Repeated strategy detected"
                    )

                    plan["steps"] = list(
                        set(plan["steps"]) | {"rebalance"}
                    )

                if repeat_count >= 3:

                    fb = self.FALLBACK_CYCLE[
                        fallback_idx % len(self.FALLBACK_CYCLE)
                    ]

                    print(
                        f"\n[Agent] Fallback strategy activated:"
                        f" {fb}"
                    )

                    plan["assignment_strategy"] = (
                        fb["assignment_strategy"]
                    )

                    plan["routing_strategy"] = (
                        fb["routing_strategy"]
                    )

                    fallback_idx += 1

                seen_plans.append(plan_key)

                state.plan = plan

                # ====================================================
                # EXECUTE
                # ====================================================

                result = self.executor.execute(
                    plan,
                    state
                )

                # ====================================================
                # SUMMARY
                # ====================================================

                print("\nRoute Summary")

                for driver in drivers:

                    driver_id = driver["driver_id"]

                    route = result["routes"].get(
                        driver_id,
                        []
                    )

                    dist = result["route_distances"].get(
                        driver_id,
                        0
                    )

                    stops = ", ".join(
                        f"{o['order_id']}"
                        f"({'H' if o.get('priority') == 'HIGH' else 'N'})"
                        for o in route
                    )

                    print(
                        f"{driver_id:<8} "
                        f"{dist:>6.2f} km "
                        f"[{stops}]"
                    )

                # ====================================================
                # VALIDATION
                # ====================================================

                validation = self.validation_tool.run(
                    result["assignments"],
                    drivers,
                    orders
                )

                if not validation["valid"]:

                    review = {
                        "approved": False,
                        "issues": validation["issues"],
                        "recommendations":
                            validation.get(
                                "recommendations",
                                []
                            ),
                        "source": "validation"
                    }

                else:

                    review = self.critic.review(
                        result,
                        state
                    )

                state.feedback.append(review)

                # ====================================================
                # SCORE CURRENT SOLUTION
                # ====================================================

                score = self._score_solution(
                    review,
                    result
                )

                print(
                    f"\nSolution Score: {score:.2f}"
                )

                if score > best_score:

                    best_score = score
                    best_result = result
                    best_plan = dict(plan)

                    print(
                        "[Agent] New best solution stored"
                    )

                # ====================================================
                # CRITIC RESULT
                # ====================================================

                status = (
                    "APPROVED"
                    if review["approved"]
                    else "REJECTED"
                )

                print(f"\nCritic Status: {status}")

                for issue in review.get(
                    "issues",
                    []
                ):
                    print(" -", issue)

                # ====================================================
                # SUCCESS
                # ====================================================

                if review["approved"]:

                    self._save_memory(
                        result,
                        plan
                    )

                    final = {
                        "approved": True,
                        "iterations": iteration + 1,
                        "plan": plan,
                        "feedback": state.feedback,
                        "result": result
                    }

                    self._save_output(final)

                    return final

                # ====================================================
                # STAGNATION DETECTION
                # ====================================================

                current_signature = tuple(
                    sorted(review.get("issues", []))
                )

                if current_signature == last_issue_signature:

                    stale_count += 1

                    print(
                        f"\n[Agent] Stagnation "
                        f"detected x{stale_count}"
                    )

                else:

                    stale_count = 0

                last_issue_signature = current_signature

                if stale_count >= 3:

                    print(
                        "\n[Agent] Force switching strategy"
                    )

                    fallback_idx += 1
                    stale_count = 0

            except Exception as e:

                print(
                    f"\nIteration {iteration+1} failed"
                )

                traceback.print_exc()

                state.feedback.append(
                    {
                        "approved": False,
                        "issues": [str(e)]
                    }
                )

        # ============================================================
        # FINAL RETURN
        # ============================================================

        print(
            "\nMax iterations reached."
        )

        final = {
            "approved": False,
            "iterations": self.MAX_ITERATIONS,
            "plan": best_plan,
            "feedback": state.feedback,
            "result": best_result
        }

        self._save_output(final)

        return final

    # ============================================================
    # SOLUTION SCORING
    # ============================================================

    def _score_solution(
        self,
        review,
        result
    ):

        score = 1000

        score -= (
            len(review.get("issues", []))
            * 100
        )

        distances = list(
            result["route_distances"].values()
        )

        if len(distances) > 1:

            spread = (
                max(distances)
                - min(distances)
            )

            score -= spread * 2

        return score

    # ============================================================
    # MEMORY UPDATE
    # ============================================================

    def _save_memory(
        self,
        result,
        plan
    ):

        for driver_id, distance in (
            result["route_distances"].items()
        ):

            self.memory.update_driver_stats(
                driver_id,
                distance,
                plan
            )

    # ============================================================
    # OUTPUT
    # ============================================================

    def _save_output(self, final):

        try:

            os.makedirs(
                os.path.dirname(
                    self._output_path
                ),
                exist_ok=True
            )

            with open(
                self._output_path,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    final["result"],
                    f,
                    indent=4
                )

            print(
                f"\nResult saved -> "
                f"{self._output_path}"
            )

        except Exception as e:

            print(
                f"\nOutput save error: {e}"
            )