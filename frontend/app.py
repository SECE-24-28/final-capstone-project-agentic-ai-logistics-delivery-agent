import streamlit as st
import sys
import os

# Ensure the frontend directory is in the path
sys.path.insert(0, os.path.dirname(__file__))

from components.sidebar import render_sidebar

st.set_page_config(page_title="Logistics Optimisation AI", page_icon="🚚", layout="wide")

render_sidebar()

st.title("Welcome to Logistics Optimisation Agent")
st.markdown("### AI-Powered Last-Mile Delivery Optimization")

col1, col2 = st.columns([1, 1])

with col1:
    st.info("Please use the sidebar to navigate to the various dashboards.")
    st.markdown("""
    **Roles available:**
    - **Admin Dashboard**: For operations managers to oversee the fleet, monitor AI actions, and analyze overall metrics.
    - **Driver Dashboard**: For individual drivers to view their upcoming deliveries, routes, and update order statuses.
    """)

with col2:
    with st.form("login_form"):
        st.markdown("### Login")
        role = st.selectbox("Select Role", ["Admin", "Driver"])
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
        
        if submit:
            if role == "Admin":
                st.switch_page("pages/01_Admin_Dashboard.py")
            else:
                st.switch_page("pages/08_Driver_Dashboard.py")
