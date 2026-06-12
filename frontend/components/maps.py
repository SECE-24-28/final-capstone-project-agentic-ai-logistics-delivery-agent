import folium
from streamlit_folium import st_folium
import streamlit as st
import pandas as pd

def render_operations_map(drivers_df, orders_df):
    if drivers_df.empty and orders_df.empty:
        st.info("No location data available to display on map.")
        return
    
    # Default to a central point if data available, else fallback
    center_lat = drivers_df['lat'].mean() if not drivers_df.empty else 11.2
    center_lon = drivers_df['lon'].mean() if not drivers_df.empty else 78.1
    
    m = folium.Map(location=[center_lat, center_lon], zoom_start=10, tiles='CartoDB dark_matter')
    
    if not drivers_df.empty:
        for idx, row in drivers_df.iterrows():
            folium.Marker(
                [row['lat'], row['lon']],
                popup=f"Driver: {row['driver_id']} | Status: {row['status']}",
                icon=folium.Icon(color="blue", icon="truck", prefix='fa')
            ).add_to(m)
            
    if not orders_df.empty:
        for idx, row in orders_df.iterrows():
            if 'lat' in row and 'lon' in row:
                folium.Marker(
                    [row['lat'], row['lon']],
                    popup=f"Order: {row['order_id']} | Status: {row.get('status', 'Pending')}",
                    icon=folium.Icon(color="green", icon="box", prefix='fa')
                ).add_to(m)
            
    st_folium(m, width=800, height=500)
