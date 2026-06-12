import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from components.sidebar import render_sidebar
from components.maps import render_operations_map
from services.api import get_orders, get_drivers

st.set_page_config(page_title="Driver Dashboard", layout="wide")
render_sidebar()

st.title("📱 Driver Dashboard")

st.info("Welcome back, Driver D001")

col_map, col_details = st.columns([2, 1])

with col_map:
    drivers_df = get_drivers()
    orders_df = get_orders()
    render_operations_map(drivers_df, orders_df)

with col_details:
    st.markdown("### Next Delivery")
    st.write("**Order:** ORD001")
    st.write("**ETA:** 12 mins")
    
    st.button("Mark Delivered", type="primary")
    st.button("Unable to Deliver")
    st.button("Request Reroute")
