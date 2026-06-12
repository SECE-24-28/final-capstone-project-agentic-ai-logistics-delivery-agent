import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from components.sidebar import render_sidebar
from components.cards import kpi_card
from services.api import get_drivers

st.set_page_config(page_title="Driver Details", layout="wide")
render_sidebar()

st.title("👤 Driver Details")

drivers_df = get_drivers()
if not drivers_df.empty:
    driver_id = st.selectbox("Select Driver", drivers_df['driver_id'].tolist())
    d_info = drivers_df[drivers_df['driver_id'] == driver_id].iloc[0]
    
    st.markdown(f"### {driver_id} Profile")
    col1, col2, col3 = st.columns(3)
    with col1: kpi_card("Rating", d_info.get("rating", "N/A"))
    with col2: kpi_card("Experience", f"{d_info.get('experience_years', 0)} Yrs")
    with col3: kpi_card("On Time Rate", f"{d_info.get('on_time_rate', 0)*100}%")
    
    st.write(d_info.to_dict())
else:
    st.info("No drivers available.")
