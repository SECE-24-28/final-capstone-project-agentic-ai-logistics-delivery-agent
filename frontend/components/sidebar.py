import streamlit as st
import os

def load_css():
    css_file = os.path.join(os.path.dirname(__file__), "..", "assets", "styles", "custom.css")
    if os.path.exists(css_file):
        with open(css_file) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def render_sidebar():
    load_css()
    with st.sidebar:
        st.title("🚚 Logistics AI")
        st.markdown("---")
        
        st.page_link("app.py", label="Login / Home", icon="🏠")
        
        st.markdown("### Admin")
        st.page_link("pages/01_Admin_Dashboard.py", label="Admin Dashboard", icon="📊")
        st.page_link("pages/02_Live_Operations.py", label="Live Operations", icon="🗺️")
        st.page_link("pages/03_Drivers.py", label="Drivers", icon="🚚")
        st.page_link("pages/05_Orders.py", label="Orders", icon="📦")
        st.page_link("pages/06_AI_Recovery_Logs.py", label="AI Logs", icon="🤖")
        st.page_link("pages/07_Analytics.py", label="Analytics", icon="📈")
        
        st.markdown("### Driver")
        st.page_link("pages/08_Driver_Dashboard.py", label="Driver Dashboard", icon="📱")
