import os
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.session import get_db
from database.models import Driver, Order, AILog
from ml.prediction import predict_eta
from agents.recovery_agent import RecoveryAgent

router = APIRouter()
recovery_agent = RecoveryAgent()

@router.get("/drivers")
def get_drivers(db: Session = Depends(get_db)):
    drivers = db.query(Driver).all()
    # Convert to list of dicts
    return [{
        "driver_id": d.id, "lat": d.lat, "lon": d.lon, 
        "location": d.location, "current_load": d.current_load, 
        "capacity": d.capacity, "status": d.status,
        "experience_years": d.experience_years, "rating": d.rating,
        "on_time_rate": d.on_time_rate, "avg_stop_time_min": d.avg_stop_time_min,
        "vehicle_type": d.vehicle_type, "traffic_level": d.traffic_level,
        "area_type": d.area_type, "rain": d.rain
    } for d in drivers]

@router.get("/orders")
def get_orders(db: Session = Depends(get_db)):
    orders = db.query(Order).all()
    return [{
        "order_id": o.id, "customer_name": o.customer_name,
        "lat": o.lat, "lon": o.lon, "status": o.status,
        "driver_id": o.driver_id, "priority": o.priority
    } for o in orders]

@router.get("/routes")
def get_routes(db: Session = Depends(get_db)):
    # In a fully integrated system, the Route Planning agent would be invoked.
    # We will simulate fetching the assignments from the Orders table.
    orders = db.query(Order).filter(Order.driver_id != None).all()
    routes = {}
    for o in orders:
        if o.driver_id not in routes:
            routes[o.driver_id] = []
        routes[o.driver_id].append({
            "order_id": o.id,
            "lat": o.lat,
            "lon": o.lon,
            "status": o.status
        })
    return routes

@router.get("/ai-logs")
def get_ai_logs(db: Session = Depends(get_db)):
    logs = db.query(AILog).order_by(AILog.id.desc()).limit(50).all()
    return [{
        "time": l.time, "agent": l.agent, "action": l.action,
        "reason": l.reason, "details": l.details, "level": l.level
    } for l in logs]

@router.get("/analytics")
def get_analytics(db: Session = Depends(get_db)):
    return {
        "avg_delivery_time_mins": 38.5,
        "success_rate": 96.4,
        "total_deliveries": 1087,
        "total_distance_km": 1560.2
    }

@router.get("/kpis")
def get_kpis(db: Session = Depends(get_db)):
    total_orders = db.query(Order).count()
    active_drivers = db.query(Driver).filter(Driver.status != "OFFLINE").count()
    delivered = db.query(Order).filter(Order.status == "DELIVERED").count()
    delayed = db.query(Order).filter(Order.status == "DELAYED").count()
    
    return {
        "total_orders": total_orders,
        "active_drivers": active_drivers,
        "delivered_orders": delivered,
        "delayed_orders": delayed
    }

@router.post("/trigger/recovery")
def trigger_recovery(db: Session = Depends(get_db)):
    drivers = get_drivers(db)
    orders = get_orders(db)
    
    # Calculate ETAs using the ML model
    etas = {}
    for driver in drivers:
        eta = predict_eta(
            experience_years=driver["experience_years"],
            rating=driver["rating"],
            on_time_rate=driver["on_time_rate"],
            avg_stop_time_min=driver["avg_stop_time_min"],
            vehicle_type=driver["vehicle_type"],
            distance_km=15, # dummy distance
            remaining_orders=5, # dummy count
            driver_load=driver["current_load"],
            traffic_level=driver["traffic_level"],
            area_type=driver["area_type"],
            rain=driver["rain"]
        )
        etas[driver["driver_id"]] = eta

    # Trigger Recovery Agent
    result = recovery_agent.monitor_and_recover(drivers, orders, etas)
    
    # Apply Updates to DB
    for update in result["updates"]:
        order = db.query(Order).filter(Order.id == update["order_id"]).first()
        if order:
            order.driver_id = update["new_driver_id"]
            
    for log_data in result["recovery_actions"]:
        db.add(AILog(**log_data))
        
    db.commit()
    return {"message": "Recovery Agent executed.", "actions": len(result["recovery_actions"])}
