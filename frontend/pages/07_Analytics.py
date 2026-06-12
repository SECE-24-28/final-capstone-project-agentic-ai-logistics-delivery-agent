import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from components.sidebar import render_sidebar
from components.charts import render_driver_productivity_chart, render_order_distribution_chart
from services.api import get_drivers

st.set_page_config(page_title="Analytics", layout="wide")
render_sidebar()

st.title("📈 Analytics")

col1, col2 = st.columns(2)

with col1:
    drivers_df = get_drivers()
    render_driver_productivity_chart(drivers_df)

with col2:
    render_order_distribution_chart()
