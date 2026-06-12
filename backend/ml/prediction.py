import joblib
import pandas as pd
import os

def load_model():
    model_path = os.path.join(os.path.dirname(__file__), "eta_model.pkl")
    if os.path.exists(model_path):
        return joblib.load(model_path)
    return None

def predict_eta(
    experience_years=5,
    rating=4.5,
    on_time_rate=0.9,
    avg_stop_time_min=8,
    vehicle_type="bike",
    distance_km=20,
    remaining_orders=10,
    driver_load=10,
    traffic_level="Medium",
    area_type="Urban",
    rain=0
):
    model = load_model()
    if not model:
        # Fallback dummy prediction if model is not trained yet
        return distance_km * 2 + remaining_orders * avg_stop_time_min

    # Prepare input as dataframe
    input_data = pd.DataFrame([{
        "experience": experience_years,
        "rating": rating,
        "on_time_rate": on_time_rate,
        "avg_stop_time": avg_stop_time_min,
        "vehicle_type": vehicle_type,
        "distance_km": distance_km,
        "remaining_orders": remaining_orders,
        "driver_load": driver_load,
        "traffic_level": traffic_level,
        "area_type": area_type,
        "rain": rain
    }])

    prediction = model.predict(input_data)
    return round(prediction[0], 2)
