class AssignmentTool:

    def __init__(self, engine):
        self.engine = engine

    def run(
        self,
        drivers,
        orders,
        strategy="nearest_zone"
    ):
        return self.engine.assign_orders(
            drivers,
            orders,
            strategy
        )