from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class AgentState:
    drivers: List[Dict]
    orders: List[Dict]

    plan: Dict = field(default_factory=dict)
    assignments: Dict = field(default_factory=dict)
    routes: Dict = field(default_factory=dict)

    # driver_id -> km
    route_distances: Dict[str, float] = field(default_factory=dict)

    # driver_id -> html path
    map_paths: Dict[str, str] = field(default_factory=dict)

    fleet_map_path: str = ""

    # critic feedback
    feedback: List[Dict] = field(default_factory=list)

    # memory context from memory.py
    memory_context: Dict = field(default_factory=dict)

    iteration: int = 0

    # -----------------------------
    # Basic safety validation (minimal fix)
    # -----------------------------
    def validate(self):
        """
        Lightweight validation to prevent runtime crashes.
        Keeps original structure intact.
        """

        if self.drivers is None:
            self.drivers = []

        if self.orders is None:
            self.orders = []

        if self.plan is None:
            self.plan = {}

        if self.assignments is None:
            self.assignments = {}

        if self.routes is None:
            self.routes = {}

        if self.route_distances is None:
            self.route_distances = {}

        if self.map_paths is None:
            self.map_paths = {}

        if self.feedback is None:
            self.feedback = []

        if self.memory_context is None:
            self.memory_context = {}

        return True