import sys
import os
import json

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from agents.agent1_v2.route_agent import RouteAgent
from agents.agent1_v2.planner import Planner
from agents.agent1_v2.executor import Executor
from agents.agent1_v2.critic import Critic
from agents.agent1_v2.memory import AgentMemory

from agents.agent1_v2.tools.assignment_tool import AssignmentTool
from agents.agent1_v2.tools.routing_tool import RoutingTool
from agents.agent1_v2.tools.clustering_tool import ClusteringTool
from agents.agent1_v2.tools.validation_tool import ValidationTool
from agents.agent1_v2.tools.map_tools import MapsTool
from agents.agent1_v2.tools.rebalance_tool import RebalanceTool

from agents.agent1_v2.engines.assignment_engine import AssignmentEngine
from agents.agent1_v2.engines.route_optimizer import RouteOptimizer


# -----------------------------
# Engines
# -----------------------------
assignment_engine = AssignmentEngine()
route_optimizer = RouteOptimizer()

# -----------------------------
# Tools
# -----------------------------
assignment_tool = AssignmentTool(assignment_engine)
routing_tool = RoutingTool(route_optimizer)
clustering_tool = ClusteringTool()
validation_tool = ValidationTool()
maps_tool = MapsTool()
rebalance_tool = RebalanceTool()

# -----------------------------
# Components
# -----------------------------
planner = Planner()
executor = Executor(
    clustering_tool,
    assignment_tool,
    routing_tool,
    maps_tool,
    rebalance_tool
)

critic = Critic()
memory = AgentMemory()

agent = RouteAgent(planner, executor, critic, memory, validation_tool)


# -----------------------------
# DATA
# -----------------------------
data_dir = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../data")
)

with open(os.path.join(data_dir, "drivers.json")) as f:
    drivers = json.load(f)

with open(os.path.join(data_dir, "orders.json")) as f:
    orders = json.load(f)


# -----------------------------
# RUN
# -----------------------------
print("\nStarting Route Planning Agent")
print(f"Drivers: {len(drivers)} | Orders: {len(orders)}")

result = agent.run(drivers, orders)


# -----------------------------
# OUTPUT
# -----------------------------
print("\n" + "=" * 50)
print(" FINAL RESULT")
print("=" * 50)

print(f"Approved   : {result['approved']}")
print(f"Iterations : {result['iterations']}")

if result.get("result"):

    r = result["result"]

    print("\nRoute Maps:")

    for driver_id, path in (r.get("map_paths") or {}).items():
        print(f"  {driver_id} -> {path}")

    if r.get("fleet_map_path"):
        print(f"  Fleet -> {r['fleet_map_path']}")