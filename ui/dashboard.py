import streamlit as st
import requests
import pandas as pd

# Configure optimal UI layout
st.set_page_config(page_title="Atmospheric Analytics", layout="wide")
st.title("Atmospheric Data Explorer")

# API endpoint routed through the internal Docker network
API_URL = "http://api:8000/api/v1/sensors/{}/history"

# State management for user input
sensor_input = st.selectbox("Select Sensor ID:", ["STATION_01", "STATION_02", "STATION_03"])

if st.button("Fetch Telemetry"):
    try:
        # Execute GET request to the decoupled FastAPI backend
        response = requests.get(API_URL.format(sensor_input))
        response.raise_for_status()
        
        payload = response.json()
        df = pd.DataFrame(payload)
        
        # Format timestamp for clean visualization mapping
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)

        # Display real-time metrics utilizing the most recent index
        latest = df.iloc[0]
        col1, col2 = st.columns(2)
        col1.metric("Latest Temperature (°C)", f"{latest['temperature_celsius']:.2f}")
        col2.metric("Latest Humidity (%)", f"{latest['humidity_percent']:.2f}")

        # Render interactive time-series visualizations
        st.subheader("Historical Temperature Trend")
        st.line_chart(df['temperature_celsius'], use_container_width=True)

        st.subheader("Historical Humidity Trend")
        st.line_chart(df['humidity_percent'], use_container_width=True)

    except requests.exceptions.HTTPError as e:
        st.error(f"Backend API Error: {e.response.status_code}. Ensure the sensor exists.")
    except requests.exceptions.ConnectionError:
        st.error("Fatal Connection Failure: Cannot reach the FastAPI server. Verify Docker containers are operational.")