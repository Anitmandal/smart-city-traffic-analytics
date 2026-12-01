
import streamlit as st
import datetime
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from startup import setup_database
from models.accident_predictor import AccidentPredictor
from app.theme import apply_theme

st.set_page_config(
    page_title="Predictive Analytics",
    page_icon="🔮",
    layout="wide"
)

setup_database()
apply_theme()

# Page styling
st.markdown("""
<style>
.prediction-header {
    background: linear-gradient(120deg, #10243d, #123b55);
    padding: 25px;
    border-radius: 15px;
    border-left: 5px solid #22d3ee;
    margin-bottom: 22px;
}

.prediction-header h1 {
    color: #e0f7ff;
    margin-bottom: 8px;
}

.prediction-header p {
    color: #a5c9dc;
    margin-bottom: 0;
}

.result-card {
    background: #12243a;
    border: 1px solid #164e63;
    border-radius: 14px;
    padding: 20px;
    min-height: 125px;
}

.result-label {
    color: #94a3b8;
    font-size: 14px;
}

.result-value {
    color: #22d3ee;
    font-size: 30px;
    font-weight: 700;
    margin-top: 8px;
}

.section-heading {
    color: #22d3ee;
    font-size: 20px;
    font-weight: 600;
    margin-bottom: 12px;
}

</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="prediction-header">
    <h1>🔮 Accident Severity Prediction</h1>
    <p>
        Analyze environmental and road conditions
        to estimate severe accident classification probability.
    </p>
</div>
""", unsafe_allow_html=True)

st.info(
    "This model uses synthetic historical data for demonstration. "
    "Its predictions are not real-time forecasts or safety guarantees."
)

# Sidebar inputs
st.sidebar.header("⚙️ Prediction Conditions")

weather = st.sidebar.selectbox(
    "Weather Condition",
    ["Clear", "Rain", "Fog", "Snow"]
)

road = st.sidebar.selectbox(
    "Road Type",
    ["Highway", "Intersection", "Residential"]
)

time = st.sidebar.time_input(
    "Time of Day",
    datetime.time(8, 0)
)

days = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

day = st.sidebar.selectbox(
    "Day of Week",
    range(7),
    format_func=lambda x: days[x]
)

st.sidebar.markdown("---")
st.sidebar.subheader("📍 Location")

lat = st.sidebar.number_input(
    "Latitude",
    min_value=-90.0,
    max_value=90.0,
    value=40.7128,
    format="%.6f"
)

lon = st.sidebar.number_input(
    "Longitude",
    min_value=-180.0,
    max_value=180.0,
    value=-74.0060,
    format="%.6f"
)

st.sidebar.markdown("---")

threshold = st.sidebar.slider(
    "Experimental Decision Threshold",
    min_value=0.05,
    max_value=0.95,
    value=0.20,
    step=0.05,
    help="A lower threshold flags more cases but may produce more false alarms."
)

st.sidebar.caption(
    "0.20 is an experimental setting, not a validated safety threshold."
)

# Prediction
if st.button("🔍 Analyze Accident Severity", type="primary"):

    try:
        with st.spinner("Analyzing selected conditions..."):

            predictor = AccidentPredictor()

            model_path = BASE_DIR / "models" / "accident_model.pkl"
            predictor.load_model(str(model_path))

            probability = predictor.predict_severity_prob(
                weather,
                road,
                time.hour,
                day,
                lat,
                lon
            )

            is_flagged = probability >= threshold

        st.markdown("---")
        st.markdown(
            '<div class="section-heading">📊 Prediction Results</div>',
            unsafe_allow_html=True
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"""
            <div class="result-card">
                <div class="result-label">Model-estimated probability</div>
                <div class="result-value">{probability:.1%}</div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="result-card">
                <div class="result-label">Decision threshold</div>
                <div class="result-value">{threshold:.0%}</div>
            </div>
            """, unsafe_allow_html=True)

        st.progress(min(max(probability, 0.0), 1.0))

        if is_flagged:
            st.warning(
                "⚠️ Severe/Fatal category flagged by the model."
            )
        else:
            st.success(
                "No severe/fatal flag at the selected threshold."
            )

        st.caption(
            "This is a model classification result, not a confirmed "
            "accident risk or prediction that an accident will occur."
        )

        # Input summary
        st.markdown("---")
        st.markdown(
            '<div class="section-heading">📋 Input Conditions</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("**🌦️ Environment**")
            st.write(f"Weather: {weather}")
            st.write(f"Road: {road}")

        with col2:
            st.markdown("**🕒 Time Information**")
            st.write(f"Time: {time.strftime('%H:%M')}")
            st.write(f"Day: {days[day]}")

        with col3:
            st.markdown("**📍 Location**")
            st.write(f"Latitude: {lat}")
            st.write(f"Longitude: {lon}")

    except FileNotFoundError:
        st.error(
            "Trained model not found. Run python models/train_models.py first."
        )

    except Exception as e:
        st.error(f"Prediction failed: {e}")
