
import streamlit as st
import pandas as pd
import plotly.express as px
import folium
import sys

from pathlib import Path
from folium.plugins import HeatMap
from streamlit_folium import st_folium

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from startup import setup_database
from database.db_config import engine
from app.theme import apply_theme


st.set_page_config(
    page_title="Accident Hotspots",
    page_icon="⚠️",
    layout="wide"
)

setup_database()
apply_theme()


# Page styling
st.markdown("""
<style>
.hotspot-header {
    background: linear-gradient(120deg, #10243d, #123b55);
    padding: 24px;
    border-radius: 14px;
    border-left: 5px solid #22d3ee;
    margin-bottom: 20px;
}

.hotspot-header h1 {
    color: #e0f7ff;
}

.hotspot-header p {
    color: #a5c9dc;
    margin-bottom: 0;
}

div[data-testid="stMetric"] {
    background: #12243a;
    border: 1px solid #164e63;
    padding: 15px;
    border-radius: 12px;
}

div[data-testid="stMetricValue"] {
    color: #22d3ee;
}

.section-heading {
    color: #22d3ee;
    font-size: 20px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# Dashboard header
st.markdown("""
<div class="hotspot-header">
    <h1>⚠️ Accident Hotspot Intelligence</h1>
    <p>
        Explore accident locations, identify high-risk areas
        and analyze historical accident patterns.
    </p>
</div>
""", unsafe_allow_html=True)

st.info(
    "This dashboard uses synthetic historical accident data "
    "for demonstration. It does not represent live emergency data."
)


# Load accident data
@st.cache_data(ttl=300)
def load_accident_data():

    df = pd.read_sql(
        "SELECT * FROM accident_records",
        engine
    )

    if df.empty:
        return df

    df["timestamp"] = pd.to_datetime(
        df["timestamp"], errors="coerce"
    )

    df["location_lat"] = pd.to_numeric(
        df["location_lat"], errors="coerce"
    )

    df["location_lon"] = pd.to_numeric(
        df["location_lon"], errors="coerce"
    )

    df = df.dropna(subset=[
        "timestamp",
        "location_lat",
        "location_lon",
        "severity"
    ])

    df = df[
        df["location_lat"].between(-90, 90)
        & df["location_lon"].between(-180, 180)
    ].copy()

    df["severity"] = (
        df["severity"].astype(str).str.strip().str.title()
    )

    df["weather_type"] = (
        df["weather_type"].fillna("Unknown").astype(str)
    )

    return df


try:

    df = load_accident_data()

    if df.empty:

        st.warning("No valid accident records found.")

    else:

        # Sidebar filters
        st.sidebar.header("🔎 Accident Filters")

        severity_options = sorted(df["severity"].unique())

        selected_severity = st.sidebar.multiselect(
            "Accident Severity",
            severity_options,
            default=severity_options
        )

        weather_options = sorted(df["weather_type"].unique())

        selected_weather = st.sidebar.multiselect(
            "Weather Condition",
            weather_options,
            default=weather_options
        )

        min_date = df["timestamp"].min().date()
        max_date = df["timestamp"].max().date()

        selected_dates = st.sidebar.date_input(
            "Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        # Apply filters
        filtered = df[
            df["severity"].isin(selected_severity)
            & df["weather_type"].isin(selected_weather)
        ].copy()

        if isinstance(selected_dates, (tuple, list)):
            if len(selected_dates) == 2:

                start_date, end_date = selected_dates

                filtered = filtered[
                    filtered["timestamp"].dt.date.between(
                        start_date, end_date
                    )
                ]

        # Accident overview
        st.markdown("---")

        st.markdown(
            '<div class="section-heading">📊 Accident Overview</div>',
            unsafe_allow_html=True
        )

        total = len(filtered)

        severe_count = filtered["severity"].isin(
            ["Severe", "Fatal"]
        ).sum()

        fatal_count = (
            filtered["severity"] == "Fatal"
        ).sum()

        # Identify repeated coordinate clusters
        if not filtered.empty:

            filtered["lat_group"] = (
                filtered["location_lat"].round(3)
            )

            filtered["lon_group"] = (
                filtered["location_lon"].round(3)
            )

            hotspot_count = (
                filtered.groupby(
                    ["lat_group", "lon_group"]
                ).size().ge(3).sum()
            )

        else:
            hotspot_count = 0

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Accidents", f"{total:,}")
        c2.metric("Severe / Fatal", f"{severe_count:,}")
        c3.metric("Fatal Accidents", f"{fatal_count:,}")
        c4.metric("Repeated Location Clusters", f"{hotspot_count:,}")

        if filtered.empty:

            st.warning("No accidents match the selected filters.")

        else:

            # Accident map
            st.markdown("---")

            st.markdown(
                '<div class="section-heading">🗺️ Accident Heatmap</div>',
                unsafe_allow_html=True
            )

            center = [
                filtered["location_lat"].mean(),
                filtered["location_lon"].mean()
            ]

            # OpenStreetMap instead of CartoDB
            accident_map = folium.Map(
                location=center,
                zoom_start=12,
                tiles="OpenStreetMap"
            )

            # Heatmap
            heat_data = filtered[
                ["location_lat", "location_lon"]
            ].values.tolist()

            HeatMap(
                heat_data,
                radius=18,
                blur=15,
                min_opacity=0.4
            ).add_to(accident_map)

            # Severe and fatal accident markers
            critical = filtered[
                filtered["severity"].isin(["Severe", "Fatal"])
            ]

            for _, row in critical.iterrows():

                color = (
                    "red" if row["severity"] == "Fatal"
                    else "orange"
                )

                popup = (
                    f"<b>Severity:</b> {row['severity']}<br>"
                    f"<b>Weather:</b> {row['weather_type']}<br>"
                    f"<b>Road:</b> {row['road_type']}<br>"
                    f"<b>Time:</b> {row['timestamp']}"
                )

                folium.CircleMarker(
                    location=[
                        row["location_lat"],
                        row["location_lon"]
                    ],
                    radius=6,
                    color=color,
                    fill=True,
                    fill_opacity=0.8,
                    popup=folium.Popup(
                        popup,
                        max_width=250
                    )
                ).add_to(accident_map)

            st_folium(
                accident_map,
                width=1100,
                height=520
            )

            st.caption(
                "Heatmap intensity represents the concentration of "
                "recorded accident locations. Red markers indicate fatal "
                "accidents; orange markers indicate severe accidents."
            )

            # Accident analytics
            st.markdown("---")

            st.markdown(
                '<div class="section-heading">📈 Accident Analytics</div>',
                unsafe_allow_html=True
            )

            col1, col2 = st.columns(2)

            with col1:

                severity_counts = (
                    filtered["severity"]
                    .value_counts()
                    .reset_index()
                )

                severity_counts.columns = [
                    "Severity", "Accidents"
                ]

                fig_severity = px.bar(
                    severity_counts,
                    x="Severity",
                    y="Accidents",
                    color="Severity",
                    title="Accidents by Severity",
                    template="plotly_dark"
                )

                fig_severity.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )

                st.plotly_chart(
                    fig_severity,
                    width="stretch"
                )

            with col2:

                weather_counts = (
                    filtered["weather_type"]
                    .value_counts()
                    .reset_index()
                )

                weather_counts.columns = [
                    "Weather", "Accidents"
                ]

                fig_weather = px.pie(
                    weather_counts,
                    names="Weather",
                    values="Accidents",
                    title="Accidents by Weather",
                    hole=0.45,
                    template="plotly_dark"
                )

                fig_weather.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)"
                )

                st.plotly_chart(
                    fig_weather,
                    width="stretch"
                )

            # Daily accident trend
            daily = (
                filtered
                .set_index("timestamp")
                .resample("D")
                .size()
                .reset_index(name="Accidents")
            )

            fig_trend = px.line(
                daily,
                x="timestamp",
                y="Accidents",
                title="Daily Accident Trend",
                markers=True,
                template="plotly_dark"
            )

            fig_trend.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(
                fig_trend,
                width="stretch"
            )

            # Accident records
            with st.expander("View Accident Records"):

                st.dataframe(
                    filtered.sort_values(
                        "timestamp",
                        ascending=False
                    ),
                    width="stretch",
                    hide_index=True
                )


except Exception as e:

    st.error(f"Unable to load accident analytics: {e}")
