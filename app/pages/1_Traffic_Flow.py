
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from startup import setup_database
from database.db_config import engine
from models.traffic_forecaster import TrafficForecaster


st.set_page_config(
    page_title="Traffic Intelligence | Smart City",
    page_icon="🚦",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #071426 0%,
        #0b1d33 55%,
        #102840 100%
    );
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #f1f7ff;
    margin-bottom: 4px;
}

.subtitle {
    color: #9db5cc;
    font-size: 15px;
    margin-bottom: 25px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    color: #e6f1ff;
    margin-top: 20px;
    margin-bottom: 12px;
}

.metric-card {
    background: linear-gradient(
        145deg,
        #102840,
        #142f49
    );
    border: 1px solid #24516b;
    border-radius: 13px;
    padding: 18px;
    min-height: 125px;
}

.metric-label {
    color: #a9c4dc;
    font-size: 13px;
    margin-bottom: 10px;
}

.metric-value {
    color: #35d6e8;
    font-size: 29px;
    font-weight: 800;
}

.metric-note {
    color: #8da9c2;
    font-size: 12px;
    margin-top: 7px;
}

.status-pill {
    display: inline-block;
    padding: 5px 12px;
    border-radius: 20px;
    background: rgba(18, 184, 201, 0.12);
    color: #35d6e8;
    font-size: 12px;
    font-weight: 600;
}

div[data-testid="stMetric"] {
    background: #102840;
    border: 1px solid #24516b;
    padding: 16px;
    border-radius: 12px;
}

div[data-testid="stMetricLabel"] {
    color: #a9c4dc;
}

div[data-testid="stMetricValue"] {
    color: #35d6e8;
}

.stSelectbox label,
.stDateInput label {
    color: #dcecff !important;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🚦 Traffic Intelligence Center</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Urban mobility monitoring, congestion analysis '
    'and machine learning-based traffic forecasting.'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<span class="status-pill">● ANALYTICS SYSTEM ACTIVE</span>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

try:
    setup_database()
except Exception as e:
    st.error(f"Database initialization failed: {e}")
    st.stop()


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_traffic_data():

    query = """
        SELECT *
        FROM traffic_flow
        ORDER BY timestamp DESC
        LIMIT 5000
    """

    df = pd.read_sql(query, engine)

    if not df.empty:

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce"
        )

        df["vehicle_count"] = pd.to_numeric(
            df["vehicle_count"],
            errors="coerce"
        )

        df["average_speed_kmh"] = pd.to_numeric(
            df["average_speed_kmh"],
            errors="coerce"
        )

        df = df.dropna(
            subset=[
                "timestamp",
                "road_segment_name",
                "vehicle_count"
            ]
        )

        df = df.sort_values("timestamp")

    return df


# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

try:

    with st.spinner("Loading traffic intelligence data..."):
        df_traffic = load_traffic_data()

    if df_traffic.empty:

        st.warning("No traffic records available in the database.")
        st.stop()

    # Latest available record for each road
    latest_data = (
        df_traffic
        .sort_values("timestamp", ascending=False)
        .drop_duplicates(
            subset=["road_segment_name"],
            keep="first"
        )
    )

    # --------------------------------------------------
    # KEY PERFORMANCE INDICATORS
    # --------------------------------------------------

    st.markdown(
        '<div class="section-title">📊 Traffic Overview</div>',
        unsafe_allow_html=True
    )

    total_vehicles = int(latest_data["vehicle_count"].sum())

    average_speed = latest_data[
        "average_speed_kmh"
    ].mean()

    road_count = latest_data[
        "road_segment_name"
    ].nunique()

    congestion = (
        latest_data["congestion_level"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    critical_roads = congestion.isin(
        ["high", "severe"]
    ).sum()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "🚗 Vehicles Monitored",
            f"{total_vehicles:,}",
            help="Sum of the latest recorded vehicle counts for each road."
        )

    with col2:
        st.metric(
            "🛣️ Average Speed",
            f"{average_speed:.1f} km/h"
            if pd.notna(average_speed)
            else "N/A"
        )

    with col3:
        st.metric(
            "📍 Road Segments",
            road_count
        )

    with col4:
        st.metric(
            "⚠️ High-Risk Congestion",
            int(critical_roads),
            help="Number of road segments currently classified as High or Severe."
        )

    st.caption(
        "Metrics use the latest available database record for each road segment. "
        "They do not necessarily represent simultaneous live measurements."
    )

    st.divider()

    # --------------------------------------------------
    # CONGESTION MONITORING
    # --------------------------------------------------

    st.markdown(
        '<div class="section-title">🚦 Road Congestion Monitoring</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1.5, 1])

    congestion_colors = {
        "Low": "#2ecc71",
        "Moderate": "#f1c40f",
        "High": "#e67e22",
        "Severe": "#e74c3c"
    }

    with col1:

        fig_congestion = px.bar(
            latest_data,
            x="road_segment_name",
            y="vehicle_count",
            color="congestion_level",
            title="Latest Recorded Vehicle Count by Road",
            color_discrete_map=congestion_colors,
            labels={
                "road_segment_name": "Road Segment",
                "vehicle_count": "Vehicle Count",
                "congestion_level": "Congestion"
            },
            template="plotly_dark"
        )

        fig_congestion.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend_title_text="Congestion Level",
            margin=dict(l=15, r=15, t=55, b=15),
            height=370
        )

        st.plotly_chart(
            fig_congestion,
            width="stretch"
        )

    with col2:

        st.markdown("#### Road Status")

        status_table = latest_data[
            [
                "road_segment_name",
                "congestion_level",
                "average_speed_kmh"
            ]
        ].copy()

        status_table = status_table.rename(
            columns={
                "road_segment_name": "Road",
                "congestion_level": "Congestion",
                "average_speed_kmh": "Speed (km/h)"
            }
        )

        st.dataframe(
            status_table,
            width="stretch",
            hide_index=True
        )

        st.markdown("#### Congestion Distribution")

        distribution = (
            latest_data["congestion_level"]
            .value_counts()
            .reset_index()
        )

        distribution.columns = [
            "Congestion Level",
            "Road Count"
        ]

        fig_pie = px.pie(
            distribution,
            names="Congestion Level",
            values="Road Count",
            hole=0.55,
            color="Congestion Level",
            color_discrete_map=congestion_colors,
            template="plotly_dark"
        )

        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=5, r=5, t=10, b=5),
            height=270,
            showlegend=True
        )

        st.plotly_chart(
            fig_pie,
            width="stretch"
        )

    st.divider()

    # --------------------------------------------------
    # ROAD-WISE HISTORICAL TRAFFIC ANALYSIS
    # --------------------------------------------------

    st.markdown(
        '<div class="section-title">📈 Historical Traffic Analysis</div>',
        unsafe_allow_html=True
    )

    road_options = sorted(
        df_traffic["road_segment_name"].unique().tolist()
    )

    selected_road = st.selectbox(
        "Select Road Segment",
        road_options,
        key="historical_road"
    )

    road_history = df_traffic[
        df_traffic["road_segment_name"] == selected_road
    ].copy()

    period = st.selectbox(
        "Historical Time Window",
        ["Last 24 Hours", "Last 7 Days", "Last 30 Days", "All Available Data"],
        index=1
    )

    latest_timestamp = road_history["timestamp"].max()

    if period == "Last 24 Hours":
        start_time = latest_timestamp - pd.Timedelta(hours=24)
        road_history = road_history[
            road_history["timestamp"] >= start_time
        ]

    elif period == "Last 7 Days":
        start_time = latest_timestamp - pd.Timedelta(days=7)
        road_history = road_history[
            road_history["timestamp"] >= start_time
        ]

    elif period == "Last 30 Days":
        start_time = latest_timestamp - pd.Timedelta(days=30)
        road_history = road_history[
            road_history["timestamp"] >= start_time
        ]

    fig_history = px.line(
        road_history.sort_values("timestamp"),
        x="timestamp",
        y="vehicle_count",
        title=f"Historical Traffic Volume — {selected_road}",
        labels={
            "timestamp": "Time",
            "vehicle_count": "Vehicle Count"
        },
        template="plotly_dark"
    )

    fig_history.update_traces(
        line=dict(color="#35d6e8", width=2.5)
    )

    fig_history.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        height=390,
        margin=dict(l=15, r=15, t=55, b=15)
    )

    st.plotly_chart(
        fig_history,
        width="stretch"
    )

    st.caption(
        f"Showing {len(road_history):,} historical records "
        f"for {selected_road}."
    )

    st.divider()

    # --------------------------------------------------
    # MACHINE LEARNING TRAFFIC FORECAST
    # --------------------------------------------------

    st.markdown(
        '<div class="section-title">🔮 24-Hour Traffic Forecast</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        "Forecast future vehicle volume using the trained Holt-Winters model."
    )

    forecast_road = st.selectbox(
        "Choose Road for Prediction",
        road_options,
        key="forecast_road"
    )

    forecast_button = st.button(
        "Generate Traffic Forecast",
        type="primary",
        width="stretch"
    )

    if forecast_button:

        try:

            model_path = (
                BASE_DIR / "models" / "traffic_models.pkl"
            )

            forecaster = TrafficForecaster()

            forecaster.load_model(str(model_path))

            forecast_values = forecaster.forecast(
                forecast_road,
                hours_ahead=24
            )

            selected_history = df_traffic[
                df_traffic["road_segment_name"] == forecast_road
            ].copy()

            selected_history = selected_history.sort_values(
                "timestamp"
            )

            last_timestamp = selected_history[
                "timestamp"
            ].max()

            future_dates = pd.date_range(
                start=last_timestamp + pd.Timedelta(hours=1),
                periods=24,
                freq="h"
            )

            df_forecast = pd.DataFrame({
                "timestamp": future_dates,
                "vehicle_count": forecast_values,
                "Type": "Predicted"
            })

            df_history_chart = selected_history[
                ["timestamp", "vehicle_count"]
            ].copy()

            # Keep the most recent 72 historical observations
            df_history_chart = df_history_chart.tail(72)

            df_history_chart["Type"] = "Historical"

            # Combine actual and predicted values
            combined_data = pd.concat(
                [
                    df_history_chart,
                    df_forecast
                ],
                ignore_index=True
            )

            fig_forecast = px.line(
                combined_data,
                x="timestamp",
                y="vehicle_count",
                color="Type",
                title=f"Historical vs Predicted Traffic — {forecast_road}",
                color_discrete_map={
                    "Historical": "#35d6e8",
                    "Predicted": "#f39c5a"
                },
                labels={
                    "timestamp": "Time",
                    "vehicle_count": "Vehicle Count"
                },
                template="plotly_dark"
            )

            fig_forecast.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                hovermode="x unified",
                height=430,
                margin=dict(l=15, r=15, t=55, b=15)
            )

            st.plotly_chart(
                fig_forecast,
                width="stretch"
            )

            # Forecast statistics
            peak_value = max(forecast_values)
            peak_index = forecast_values.index(peak_value)

            average_forecast = sum(
                forecast_values
            ) / len(forecast_values)

            forecast_col1, forecast_col2, forecast_col3 = (
                st.columns(3)
            )

            with forecast_col1:
                st.metric(
                    "Average Predicted Volume",
                    f"{average_forecast:,.0f}"
                )

            with forecast_col2:
                st.metric(
                    "Peak Predicted Volume",
                    f"{peak_value:,.0f}"
                )

            with forecast_col3:
                st.metric(
                    "Forecast Duration",
                    "24 Hours"
                )

            st.info(
                f"Highest predicted traffic is expected around "
                f"{future_dates[peak_index].strftime('%d %b, %H:%M')} "
                f"with approximately {peak_value:,.0f} vehicles."
            )

            st.caption(
                "Predictions are generated by the trained Holt-Winters model. "
                "They are estimates, not live traffic measurements."
            )

        except FileNotFoundError:
            st.error(
                "Traffic forecasting model file was not found. "
                "Please run python models/train_models.py."
            )

        except Exception as e:
            st.error(f"Forecast generation failed: {e}")

    st.divider()

    # --------------------------------------------------
    # DATA SOURCE INFORMATION
    # --------------------------------------------------

    st.markdown(
        '<div class="section-title">🗄️ Data Information</div>',
        unsafe_allow_html=True
    )

    info1, info2, info3 = st.columns(3)

    with info1:
        st.metric(
            "Records Loaded",
            f"{len(df_traffic):,}"
        )

    with info2:
        st.metric(
            "First Recorded Date",
            df_traffic["timestamp"].min().strftime("%d %b %Y")
        )

    with info3:
        st.metric(
            "Latest Recorded Date",
            df_traffic["timestamp"].max().strftime("%d %b %Y")
        )

    st.caption(
        "Source: traffic_flow database table | "
        "Data is refreshed automatically every 5 minutes. "
        "Use the refresh button to clear the cache manually."
    )

    if st.button("🔄 Refresh Traffic Data"):
        load_traffic_data.clear()
        st.rerun()

except Exception as e:

    st.error(
        f"Unable to load the Traffic Intelligence Dashboard: {e}"
    )

    st.info(
        "Check your database connection and make sure the "
        "traffic_flow table is initialized."
    )
