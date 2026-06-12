import requests
import pandas as pd
import streamlit as st

BASE_URL = "http://localhost:8000"

@st.cache_data(ttl=10)
def fetch_json(endpoint):
    try:
        response = requests.get(f"{BASE_URL}{endpoint}")
        if response.status_code == 200:
            return response.json()
    except requests.exceptions.RequestException:
        pass
    return None

def get_drivers():
    data = fetch_json("/drivers")
    if data:
        return pd.DataFrame(data)
    # Dummy fallback
    return pd.DataFrame([
        {"driver_id": "D001", "lat": 11.2194, "lon": 78.1670, "status": "AVAILABLE", "rating": 4.6}
    ])

def get_orders():
    data = fetch_json("/orders")
    if data:
        return pd.DataFrame(data)
    return pd.DataFrame([
        {"order_id": "ORD001", "lat": 11.2294, "lon": 78.1770, "status": "PENDING"}
    ])

def get_routes():
    data = fetch_json("/routes")
    if data:
        return data
    return {}

def get_ai_logs():
    data = fetch_json("/ai-logs")
    if data:
        return data
    return []

def get_analytics():
    data = fetch_json("/analytics")
    if data:
        return data
    return {"avg_delivery_time_mins": 0, "success_rate": 0, "total_deliveries": 0, "total_distance_km": 0}

def get_kpis():
    data = fetch_json("/kpis")
    if data:
        return data
    return {"total_orders": 0, "active_drivers": 0, "delivered_orders": 0, "delayed_orders": 0}
