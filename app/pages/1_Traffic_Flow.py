
import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

# Get project root directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from startup import setup_database
from database.db_config import engine
from models.traffic_forecaster import TrafficForecaster

st.set_page_config(
    page_title="Traffic Flow",
    page_icon="🚦",
    layout="wide"
)

# Initialize database before running queries
setup_database()

st.title("🚦 Traffic Flow & Forecasting")
st.markdown("Monitor current congestion and forecast future traffic volume.")


@st.cache_data
def load_data():
    query = """
        SELECT * FROM traffic_flow
        ORDER BY timestamp DESC
        LIMIT 5000
    """
    df = pd.read_sql(query, engine)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


try:
    df_traffic = load_data()

    if df_traffic.empty:
        st.warning("No traffic data found in database.")
    else:
        # Current Congestion Overview
        st.subheader("Current Congestion Overview")

        latest_data = df_traffic.drop_duplicates(
            subset=["road_segment_name"],
            keep="first"
        )

        col1, col2 = st.columns([2, 1])

        with col1:
            fig = px.bar(
                latest_data,
                x="road_segment_name",
                y="vehicle_count",
                color="congestion_level",
                title="Latest Vehicle Count by Road Segment",
                color_discrete_map={
                    "Low": "green",
                    "Moderate": "yellow",
                    "High": "orange",
                    "Severe": "red"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.dataframe(
                latest_data[
                    [
                        "road_segment_name",
                        "congestion_level",
                        "average_speed_kmh"
                    ]
                ]
            )

        st.markdown("---")

        # Traffic Forecasting
        st.subheader("Traffic Volume Forecast (Next 24 Hours)")

        road_to_forecast = st.selectbox(
            "Select Road Segment",
            latest_data["road_segment_name"].tolist()
        )

        forecaster = TrafficForecaster()

        try:
            model_path = BASE_DIR / "models" / "traffic_models.pkl"
            forecaster.load_model(str(model_path))

            forecast_values = forecaster.forecast(
                road_to_forecast,
                hours_ahead=24
            )

            last_timestamp = latest_data[
                latest_data["road_segment_name"] == road_to_forecast
            ]["timestamp"].iloc[0]

            future_dates = pd.date_range(
                start=last_timestamp + pd.Timedelta(hours=1),
                periods=24,
                freq="h"
            )

            df_forecast = pd.DataFrame({
                "timestamp": future_dates,
                "predicted_vehicle_count": forecast_values
            })

            fig2 = px.line(
                df_forecast,
                x="timestamp",
                y="predicted_vehicle_count",
                title=f"Forecasted Volume for {road_to_forecast}"
            )

            st.plotly_chart(fig2, use_container_width=True)

        except Exception as e:
            st.error(f"Error loading forecasting model: {e}")

except Exception as e:
    st.error(f"Database error: {e}")
