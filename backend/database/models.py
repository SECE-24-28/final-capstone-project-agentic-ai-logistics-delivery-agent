from sqlalchemy import Column, Integer, String, Float
from database.session import Base

class Driver(Base):
    __tablename__ = "drivers"

    id = Column(String, primary_key=True, index=True)
    lat = Column(Float)
    lon = Column(Float)
    location = Column(String)
    current_load = Column(Integer, default=0)
    capacity = Column(Integer, default=12)
    status = Column(String, default="AVAILABLE")
    experience_years = Column(Integer)
    rating = Column(Float)
    on_time_rate = Column(Float)
    avg_stop_time_min = Column(Integer)
    vehicle_type = Column(String)
    traffic_level = Column(String)
    area_type = Column(String)
    rain = Column(Integer, default=0)

class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, index=True)
    customer_name = Column(String)
    lat = Column(Float)
    lon = Column(Float)
    status = Column(String, default="PENDING")
    driver_id = Column(String, nullable=True)
    priority = Column(String, default="NORMAL")

class AILog(Base):
    __tablename__ = "ai_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    time = Column(String)
    agent = Column(String)
    action = Column(String)
    reason = Column(String)
    details = Column(String)
    level = Column(String)
