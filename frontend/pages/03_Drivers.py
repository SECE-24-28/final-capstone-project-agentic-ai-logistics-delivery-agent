import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from components.sidebar import render_sidebar
from services.api import get_drivers

st.set_page_config(page_title="Drivers", layout="wide")
render_sidebar()

st.title("🚚 Drivers Directory")

drivers_df = get_drivers()
if not drivers_df.empty:
    st.dataframe(drivers_df, use_container_width=True)
else:
    st.info("No drivers available.")
