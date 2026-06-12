import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

def render_deliveries_per_hour_chart():
    # Dummy data
    hours = ["08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00"]
    deliveries = [10, 25, 45, 60, 50, 30, 20]
    
    fig = px.line(x=hours, y=deliveries, markers=True, title="Deliveries Per Hour")
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#F8FAFC",
        xaxis_title="Time",
        yaxis_title="Deliveries"
    )
    fig.update_traces(line_color="#2563EB")
    st.plotly_chart(fig, use_container_width=True)

def render_driver_productivity_chart(drivers_df):
    if drivers_df.empty:
        st.info("No driver data for chart")
        return
    # Use rating as dummy productivity proxy
    fig = px.bar(drivers_df, x="driver_id", y="rating", title="Driver Rating / Productivity")
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#F8FAFC"
    )
    fig.update_traces(marker_color="#22C55E")
    st.plotly_chart(fig, use_container_width=True)

def render_order_distribution_chart():
    # Dummy distribution
    labels = ['Delivered', 'In Transit', 'Delayed', 'Pending']
    values = [1087, 100, 17, 44]
    
    fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.4)])
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#F8FAFC",
        title="Order Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)
