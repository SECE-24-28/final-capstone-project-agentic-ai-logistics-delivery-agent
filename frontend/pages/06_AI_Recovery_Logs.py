import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from components.sidebar import render_sidebar
from components.tables import render_ai_logs_table
from services.api import get_ai_logs

st.set_page_config(page_title="AI Recovery Logs", layout="wide")
render_sidebar()

st.title("🤖 AI Recovery Logs")

logs = get_ai_logs()
render_ai_logs_table(logs)
