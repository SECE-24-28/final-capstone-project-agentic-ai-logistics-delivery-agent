import json
import os
import sys

# Ensure backend path is recognized
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.session import engine, Base, SessionLocal
from database.models import Driver, Order, AILog

def seed_db():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Load drivers
    drivers_file = os.path.join(os.path.dirname(__file__), "..", "data", "drivers.json")
    if os.path.exists(drivers_file):
        with open(drivers_file, "r") as f:
            drivers_data = json.load(f)
            for d in drivers_data:
                # check if exists
                existing = db.query(Driver).filter(Driver.id == d["driver_id"]).first()
                if not existing:
                    driver = Driver(
                        id=d["driver_id"],
                        lat=d["lat"],
                        lon=d["lon"],
                        location=d["location"],
                        current_load=d.get("current_load", 0),
                        capacity=d.get("capacity", 12),
                        status=d.get("status", "AVAILABLE"),
                        experience_years=d.get("experience_years", 1),
                        rating=d.get("rating", 4.5),
                        on_time_rate=d.get("on_time_rate", 0.9),
                        avg_stop_time_min=d.get("avg_stop_time_min", 5),
                        vehicle_type=d.get("vehicle_type", "bike"),
                        traffic_level=d.get("traffic_level", "Low"),
                        area_type=d.get("area_type", "Urban"),
                        rain=d.get("rain", 0)
                    )
                    db.add(driver)

    # Add mock orders if empty
    if db.query(Order).count() == 0:
        orders = [
            Order(id="ORD001", customer_name="Alice", lat=11.2294, lon=78.1770, status="PENDING", priority="HIGH"),
            Order(id="ORD002", customer_name="Bob", lat=11.4693, lon=78.1969, status="IN_TRANSIT", driver_id="D003"),
            Order(id="ORD003", customer_name="Charlie", lat=11.0850, lon=78.1500, status="DELIVERED", driver_id="D005")
        ]
        db.add_all(orders)

    # Add mock logs if empty
    if db.query(AILog).count() == 0:
        logs = [
            AILog(time="10:00 AM", agent="Route Planning Agent", action="Assigned Routes", reason="Initial planning", details="Assigned 10 orders to D001", level="Info"),
            AILog(time="10:15 AM", agent="Recovery Agent", action="Reassigned Order", reason="Driver delayed", details="Reassigned ORD002 from D001 to D003", level="Warning")
        ]
        db.add_all(logs)

    db.commit()
    db.close()
    print("Database seeded successfully!")

if __name__ == "__main__":
    seed_db()
