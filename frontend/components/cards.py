import streamlit as st

def kpi_card(title, value):
    st.markdown(f"""
    <div class="kpi-card">
        <h3>{title}</h3>
        <h2>{value}</h2>
    </div>
    """, unsafe_allow_html=True)

def log_card(log):
    level = log.get("level", "Info").lower()
    st.markdown(f"""
    <div class="log-item log-{level}">
        <strong>[{log['time']}] {log['agent']}</strong>: {log['action']}<br/>
        <small>{log['details']}</small>
    </div>
    """, unsafe_allow_html=True)
