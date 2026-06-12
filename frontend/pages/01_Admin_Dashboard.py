import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from components.sidebar import render_sidebar
from components.cards import kpi_card, log_card
from components.maps import render_operations_map
from components.charts import render_deliveries_per_hour_chart
from services.api import get_kpis, get_drivers, get_orders, get_ai_logs

st.set_page_config(page_title="Admin Dashboard", layout="wide")
render_sidebar()

st.title("📊 Admin Dashboard Overview")

kpis = get_kpis()
col1, col2, col3, col4 = st.columns(4)
with col1: kpi_card("Total Orders", kpis.get("total_orders", 0))
with col2: kpi_card("Active Drivers", kpis.get("active_drivers", 0))
with col3: kpi_card("Delivered", kpis.get("delivered_orders", 0))
with col4: kpi_card("Delayed", kpis.get("delayed_orders", 0))

st.markdown("---")

col_map, col_logs = st.columns([3, 1])

with col_map:
    st.markdown("### Live Operations Map")
    drivers_df = get_drivers()
    orders_df = get_orders()
    render_operations_map(drivers_df, orders_df)

    st.markdown("### Deliveries Per Hour")
    render_deliveries_per_hour_chart()

with col_logs:
    st.markdown("### AI Activity Feed")
    logs = get_ai_logs()
    for log in logs[:5]:  # show top 5
        log_card(log)
