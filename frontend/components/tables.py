import streamlit as st
import pandas as pd

def render_orders_table(orders_df):
    if orders_df.empty:
        st.info("No orders found.")
        return
    
    # Just render the dataframe for now
    st.dataframe(orders_df, use_container_width=True)

def render_ai_logs_table(logs):
    if not logs:
        st.info("No logs found.")
        return
    
    df = pd.DataFrame(logs)
    st.dataframe(df, use_container_width=True)
