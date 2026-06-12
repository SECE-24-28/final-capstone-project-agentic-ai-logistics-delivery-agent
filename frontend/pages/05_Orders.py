import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from components.sidebar import render_sidebar
from components.tables import render_orders_table
from services.api import get_orders

st.set_page_config(page_title="Orders", layout="wide")
render_sidebar()

st.title("📦 Orders Management")

orders_df = get_orders()
render_orders_table(orders_df)
