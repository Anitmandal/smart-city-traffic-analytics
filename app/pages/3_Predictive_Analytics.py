
import streamlit as st
import datetime
import sys
from pathlib import Path

# Get project root directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from startup import setup_database
from models.accident_predictor import AccidentPredictor

st.set_page_config(
    page_title="Predictive Analytics",
    page_icon="🔮",
    layout="wide"
)

# Initialize database
setup_database()

st.title("🔮 Predictive Analytics")
st.markdown(
    "Predict the probability of a severe or fatal accident "
    "based on current conditions."
)

st.sidebar.header("Input Conditions")

# Weather condition
weather_type = st.sidebar.selectbox(
    "Weather Condition",
    ["Clear", "Rain", "Fog", "Snow"]
)

# Road type
road_type = st.sidebar.selectbox(
    "Road Type",
    ["Highway", "Intersection", "Residential"]
)

# Time of day
time = st.sidebar.time_input(
    "Time of Day",
    datetime.time(8, 0)
)

# Day of week
days = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

day_of_week = st.sidebar.selectbox(
    "Day of Week",
    [0, 1, 2, 3, 4, 5, 6],
    format_func=lambda x: days[x]
)

# Location coordinates
st.sidebar.markdown("---")
st.sidebar.markdown("**Location (Coordinates)**")

lat = st.sidebar.number_input(
    "Latitude",
    value=40.7128
)

lon = st.sidebar.number_input(
    "Longitude",
    value=-74.0060
)

# Prediction button
if st.sidebar.button("Predict Severity Probability"):

    try:
        predictor = AccidentPredictor()

        # Load trained model
        model_path = BASE_DIR / "models" / "accident_model.pkl"
        predictor.load_model(str(model_path))

        hour = time.hour

        # Predict accident severity probability
        probability = predictor.predict_severity_prob(
            weather_type,
            road_type,
            hour,
            day_of_week,
            lat,
            lon
        )

        st.subheader("Prediction Result")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Severe/Fatal Accident Probability",
                f"{probability:.1%}"
            )

        with col2:
            if probability > 0.5:
                st.error(
                    "⚠️ High Risk Conditions. Extreme caution advised."
                )

            elif probability > 0.2:
                st.warning(
                    "⚡ Moderate Risk Conditions. Drive carefully."
                )

            else:
                st.success("✅ Low Risk Conditions.")

        # Feature summary
        st.markdown("---")
        st.markdown("### Feature Inputs Summary")

        st.write(f"- **Weather:** {weather_type}")
        st.write(f"- **Road:** {road_type}")
        st.write(f"- **Time:** {time.strftime('%H:%M')} (Hour: {hour})")
        st.write(f"- **Day:** {days[day_of_week]}")
        st.write(f"- **Latitude:** {lat}")
        st.write(f"- **Longitude:** {lon}")

    except Exception as e:
        st.error(
            f"Error making prediction: {e}. Ensure models are trained."
        )
