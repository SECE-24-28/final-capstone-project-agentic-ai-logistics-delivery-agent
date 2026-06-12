import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from components.sidebar import render_sidebar
from components.maps import render_operations_map
from services.api import get_drivers, get_orders

st.set_page_config(page_title="Live Operations", layout="wide")
render_sidebar()

st.title("🗺️ Live Operations")

col_map, col_panel = st.columns([3, 1])

with col_map:
    drivers_df = get_drivers()
    orders_df = get_orders()
    render_operations_map(drivers_df, orders_df)

with col_panel:
    st.markdown("### Driver Details")
    if not drivers_df.empty:
        driver = st.selectbox("Select Driver", drivers_df['driver_id'].tolist())
        d_info = drivers_df[drivers_df['driver_id'] == driver].iloc[0]
        st.write(f"**Location:** {d_info.get('location', 'Unknown')}")
        st.write(f"**Status:** {d_info.get('status', 'Unknown')}")
        st.write(f"**Capacity:** {d_info.get('current_load', 0)} / {d_info.get('capacity', 0)}")
    
    st.markdown("---")
    st.markdown("### AI Agent Status")
    st.success("Active Recovery System: **ONLINE**")
